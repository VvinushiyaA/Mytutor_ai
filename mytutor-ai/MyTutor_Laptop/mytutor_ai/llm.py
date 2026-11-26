"""
One model client for the course.

Everything that can change during the semester lives in `course_config.py`,
which sits next to this file: the backends, the model names and any
published price. Nothing here hardcodes them, so when a model is retired
mid-semester that config file is the only thing to edit and every notebook keeps
working untouched.

Every backend speaks the OpenAI chat-completions dialect. A model name carries
its backend, so notebook code never says which endpoint it is talking to.

    llm.list_models()                                         what the backends offer
    llm.chat("gemini-3.1-flash-lite", system=..., user=...)   send a prompt
    llm.compare(system=..., user=..., models=(..., ...))      the same prompt on two models
    llm.count_tokens(model, text)                             exact, where the backend supports it
    llm.estimate_tokens(text)                                 rough, offline, always available
"""
import json
import os
import urllib.error
import urllib.request

from openai import APIConnectionError, OpenAI, Timeout

try:
    import course_config as course
except ImportError as exc:  # pragma: no cover
    raise ImportError(
        "course_config.py not found. It holds the endpoints and the model "
        "names, and it has to sit in the same folder as llm.py. Run "
        "build_material.py and work inside the tree it writes, not the "
        "repository root."
    ) from exc


class ModelError(RuntimeError):
    """Configuration or API failure. Never swallowed, never retried silently."""


class ContextTooLarge(ModelError):
    """Input too large for this model, raised before anything is generated:
    either a cap this course imposes, or the backend's own refusal."""


# Re-exported so notebooks and tests can read them without importing the config.
MODELS = course.MODELS
PRICES = course.PRICES
MAX_INPUT_TOKENS = course.MAX_INPUT_TOKENS

# The backends that accept any model id they serve. At most one may exist: a
# bare id names no backend, so two free-choice backends would make the same
# call ambiguous, and that is a configuration error worth stopping on at
# import, before any student cell runs.
_FREE = [b for b in course.BACKENDS if b["allow_any_model"]]
if len(_FREE) > 1:
    raise ImportError(
        "course_config.py error: at most one backend may set allow_any_model, "
        "otherwise a raw model id does not say which backend to call."
    )


def _load_dotenv():
    """
    Fill os.environ from a `.env` file next to this module.

    A real environment variable always wins: this only fills what is not already
    set. Otherwise a key exported for one run would be silently overridden by a
    stale file, which is the kind of failure that costs an afternoon.

    On the course server the key arrives the same way: a `.env` carrying it is
    placed next to this file when the container starts, so there is one path to
    look at and it is the same one here and at home.
    """
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("export "):
                line = line[len("export "):].lstrip()
            key, sep, value = line.partition("=")
            if not sep:
                continue
            key, value = key.strip(), value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
            if value:
                os.environ.setdefault(key, value)


_load_dotenv()


def _api_key(backend):
    key = os.environ.get(backend["api_key_env"])
    if not key:
        # Each backend says how ITS key is obtained. One is provided with the
        # course and one the student fetches for themselves, so a single message
        # would be wrong for somebody, and being told to contact the instructor
        # about a key only you can issue is worse than no message at all.
        raise ModelError(f"{backend['api_key_env']} not set.\n\n{backend['key_help']}")
    return key


def _resolve(model):
    """Turn a model name into (backend, the id that backend expects)."""
    if model in course.MODELS:
        return course.MODELS[model]
    # A Gemini id that is not in MODELS is a typo, never a free choice: no
    # free-choice backend serves Gemini, so passing it on would answer a
    # misspelling with an obscure remote error instead of the list of names.
    if _FREE and not model.startswith("gemini-"):
        return _FREE[0], model
    raise ModelError(
        f"Unknown model name {model!r}. Use one of: {', '.join(course.MODELS)}."
    )


def _client(backend):
    # Accept-Encoding is pinned to gzip on purpose, for every backend. The
    # image ships httpx2 2.12.0 together with Brotli 1.1.0, and that pair
    # cannot decode a brotli-encoded response at all: httpx2 selects the Brotli
    # library's `process()` and then calls it with `output_buffer_limit=`,
    # which that function does not accept, so every such response dies with
    #
    #     TypeError: process() takes no keyword arguments
    #
    # It is not occasional. It fails every time the server chooses brotli, and
    # a server may choose it for some responses and not others, so it surfaces
    # as a random explosion mid-notebook. Not offering brotli means the broken
    # decoder is never reached. gzip compresses this traffic just as well, and
    # the fix costs nothing. This is a property of the container image, not of
    # any backend, so it is applied unconditionally.
    # A timeout, because the default is ten minutes. Measured, these prompts
    # answer in 5 to 30 seconds, and a backend that shares its hardware can be
    # slower again, but nothing here legitimately runs for minutes. A
    # request does occasionally stall: one did during verification and blocked a
    # notebook for the full ten minutes before failing. Ninety seconds is far
    # above anything observed and short enough that a student sees an error
    # rather than a frozen cell, and retries are left off on purpose so a
    # failure is visible instead of quietly tripled.
    # Connecting gets five seconds of those ninety, not all of them. Opening a
    # connection to a backend that is up takes a fraction of a second; one
    # that is switched off or firewalled simply never answers, and with the
    # full ninety a student would stare at a frozen cell for up to three minutes
    # before learning that. Five seconds is still generous for a slow network.
    # Timeout comes from openai, not httpx, because the image's openai is
    # built on httpx2 and plain httpx is not guaranteed to be installed there.
    return OpenAI(
        api_key=_api_key(backend),
        base_url=backend["base_url"],
        default_headers={"Accept-Encoding": "gzip, deflate"},
        timeout=Timeout(90.0, connect=5.0),
        # One retry, not none and not three. A stall is transient and did recur
        # during verification, so zero retries turns a blip into a failed
        # notebook. Three would hide a real outage behind four and a half
        # minutes of silence. One recovers the blip and still surfaces anything
        # persistent quickly.
        max_retries=1,
    )


def _others(backend):
    """The names of every backend except this one, for telling a student
    where to go when this one does not answer."""
    return ", ".join(b["name"] for b in course.BACKENDS if b is not backend)


def _model_modes(backend):
    """
    What each model of this backend is for, as {model id: mode}, e.g. "chat".

    Read from the backend itself, because the OpenAI-compatible /models endpoint
    does not say, and a guess from the name listed rerankers as chat models.
    """
    if not backend["model_info_url"]:
        raise ModelError(
            f"The {backend['name']} backend cannot say which of its models are "
            "chat models: set model_info_url in course_config.py."
        )
    request = urllib.request.Request(
        backend["model_info_url"],
        headers={"Authorization": f"Bearer {_api_key(backend)}"},
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            rows = json.loads(response.read().decode())["data"]
    except urllib.error.HTTPError as exc:
        raise ModelError(f"model info {exc.code}: {exc.read().decode()[:300]}") from exc
    except Exception as exc:
        raise ModelError(f"model info failed: {exc}") from exc
    return {row["model_name"].split("/")[-1]: row["model_info"]["mode"] for row in rows}


def _describe(model_id):
    """
    Tier and generation, read off the name Google gave the model.

    Not a judgement, a reading: their own scheme is flash-lite, then flash, then
    pro, and the number is the generation. Saying which is better or cheaper for
    a given task is exactly what a student should work out for themselves, so
    nothing here does it for them.
    """
    name = model_id.lower()
    tier = ("flash-lite" if "flash-lite" in name else
            "flash" if "flash" in name else
            "pro" if "pro" in name else "")
    digits = "".join(c for c in name if c.isdigit() or c == ".")
    generation = digits.strip(".").split(".")[0:2]
    gen = ".".join(generation) if generation and generation[0] else ""
    return tier, gen


def list_models():
    """
    Print every model you can use, exactly as you must type it, and return the ids.

    This is the menu. The names are the real ones the provider uses, so what you
    learn here is what you will type anywhere else.
    """
    ids = []
    failures = []
    for position, backend in enumerate(course.BACKENDS):
        if position:
            print()
        try:
            # No retry for the menu. A retry exists to save a paid call from a
            # blip; a listing that misses one is repeated by running the cell
            # again, and without the retry a backend that is down costs every
            # notebook's first cell five seconds instead of ten.
            available = _client(backend).with_options(max_retries=0).models.list()
        except ModelError as exc:
            print(f"{backend['name']}: not set up yet, so its models are not listed.")
            print(f"  {exc}\n")
            continue
        except APIConnectionError:
            # A backend that does not answer is an outage, not a mistake in the
            # notebook, and the other backends are unaffected by it. Raising
            # here would stop Run All at the first cell of every notebook, so
            # the student is told plainly and the menu carries on without it.
            print(f"{backend['name']}: not reachable right now, so its models are "
                  "not listed and calls to them will fail.")
            if _others(backend):
                print(f"  The models of {_others(backend)} are not affected and "
                      "work as usual.")
            continue
        except Exception as exc:
            # A wrong key or a server error will not heal by waiting, so it
            # still raises, but only after the other backends are listed:
            # stopping at the first one would hide a menu that works.
            print(f"{backend['name']}: failed, the error is printed below the menu.")
            failures.append(f"could not list models on {backend['base_url']}: {exc}")
            continue

        served = [item.id.split("/")[-1] for item in available.data]
        print(f"{backend['name']}")

        if backend["allow_any_model"]:
            modes = _model_modes(backend)
            chat_models = sorted(m for m in served if modes.get(m) == "chat")
            other = sorted(f"{m} ({modes.get(m, 'unknown')})"
                           for m in served if modes.get(m) != "chat")
            ids.extend(chat_models)
            print(f"\n  {len(chat_models)} models, and you can type any of them:\n")
            for m in chat_models:
                print(f"    {m}")
            if other:
                print("\n  Also served, but NOT chat models, so chat() will fail on them:")
                print(f"    {', '.join(other)}")
            print("\n  Self-hosted, so no per-token price is published and cost_usd "
                  "comes back None.")
        else:
            mine = [t for a, (b, t) in course.MODELS.items() if b is backend]
            ids.extend(mine)
            print(f"\n  {len(mine)} models, and only these. Type the name exactly:\n")
            # A backend none of whose models has a price is self-hosted. Its
            # names follow no provider's tier scheme, so reading one off them
            # printed nonsense such as "generation 3.54" for qwen3.5-4b, and
            # the footer promised a cost_usd that comes back None.
            if not any(a in course.PRICES for a, (b, _t) in course.MODELS.items()
                       if b is backend):
                for m in mine:
                    print(f"    {m}")
                print("\n  Self-hosted, so no per-token price is published and cost_usd "
                      "comes back None.")
                # What else a student must know about this backend is the
                # course's to say, so it lives in course_config, not here.
                for line in backend.get("notice", "").splitlines():
                    print(f"  {line}")
                continue
            width = max(len(m) for m in mine)
            for m in mine:
                tier, gen = _describe(m)
                extra = f"{tier}" + (f", generation {gen}" if gen else "")
                print(f"    {m:<{width}}   {extra}")
            print(f"\n  The provider's own tiers, smallest first: flash-lite, flash, pro.")
            print(f"  The number is the generation. Nothing here says which is better")
            print(f"  or cheaper for your task. Every call returns cost_usd, so measure it.")
            hidden = len(served) - len(mine)
            if hidden > 0:
                print(f"\n  The backend serves {hidden} more, including image, video, speech")
                print(f"  and embedding models. This course does not offer them, so they")
                print(f"  are out of reach here.")
    if failures:
        raise ModelError("\n".join(failures))
    return ids


def estimate_tokens(text):
    """
    Rough offline estimate, about one token per four characters.

    Free and instant, so use it when you only want a sense of how big something
    is. Use count_tokens when the number has to be right.
    """
    return len(text) // 4


def count_tokens(model, text):
    """
    Exact input token count, straight from the backend's own tokenizer.

    Not every backend exposes one. Where this one does not, the call raises and
    points at estimate_tokens rather than quietly guessing, because a number
    that looks exact and is not is worse than an admitted estimate.
    """
    backend, resolved = _resolve(model)
    if not backend["count_tokens_url"]:
        raise ModelError(
            f"The {backend['name']} backend has no token-counting endpoint. "
            "Use llm.estimate_tokens(text) for an approximate figure."
        )
    url = backend["count_tokens_url"].format(model=resolved)
    payload = {"contents": [{"parts": [{"text": text}]}]}
    request = urllib.request.Request(
        f"{url}?key={_api_key(backend)}",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return json.loads(response.read().decode())["totalTokens"]
    except urllib.error.HTTPError as exc:
        raise ModelError(f"countTokens {exc.code}: {exc.read().decode()[:300]}") from exc
    except Exception as exc:
        raise ModelError(f"countTokens failed: {exc}") from exc


def cost_of(tokens, model):
    """
    What `tokens` of input would cost on `model`. An estimate: prices move.

    The model is required. There used to be a default, which silently priced
    everything at one model's rate and made a number look like a fact about your
    work when it was a fact about a default nobody chose.

    Returns None where no price is published for that model, the self-hosted
    ones, because a number invented here would be read as real money.
    """
    price = course.PRICES.get(model)
    if price is None:
        if model not in course.MODELS and not _FREE:
            raise ModelError(
                f"Unknown model name {model!r}. Use one of: "
                f"{', '.join(course.MODELS)}."
            )
        return None
    return tokens * price["input"] / 1_000_000


def usd(amount, places=6):
    """
    Format a cost for printing, or "n/a" where there is no price to print.

    `cost_of` and `chat` return None whenever no per-token price is published
    for the model. An f-string
    format spec raises TypeError on None, so a notebook that prints a cost dies
    on its own summary line immediately after a successful model call. Losing
    the answer to the line that reports what it cost is a poor first
    experience, and the fix belongs here rather than in twenty notebook cells.
    """
    return "n/a" if amount is None else f"${amount:.{places}f}"


def usd_total(calls, places=6):
    """
    Format the summed cost of several `chat` results, or "n/a" if any has no price.

    `calls` is any iterable of what `chat` returned. Summing them with
    `c["cost_usd"] or 0.0` keeps the line from crashing on None, but on a
    backend that publishes no price it prints $0.000000, and that zero is
    false: the calls were not free, they were unpriced. One unpriced call
    makes the whole total unknown, so the total is "n/a". As with `usd`, the
    fix belongs here, once, rather than in every notebook cell that adds up.

    No calls at all print $0.000000, because nothing was spent. A result
    without a "cost_usd" key is not a `chat` result and raises KeyError.
    """
    costs = [c["cost_usd"] for c in calls]
    if any(cost is None for cost in costs):
        return "n/a"
    return usd(sum(costs), places)


def chat(model, system, user, *, max_input_tokens=None):
    """
    Send one prompt and return the reply plus what it cost.

    Returns a dict with: text, model, input_tokens, output_tokens, cost_usd.
    cost_usd is None on a backend with no published price.

    Raises ContextTooLarge, before anything is generated, when the input
    exceeds a cap this course imposes or the model's own context window.
    Raises ModelError on a missing key or an API failure. Nothing is caught
    and turned into a plausible-looking empty answer.

    There is no temperature argument, on purpose. The course models are
    reasoning models tuned end to end at their default sampling, and Google's
    guidance for the Gemini 3 family is to leave it there: values below 1.0
    "may lead to unexpected behavior, such as looping or degraded performance".
    The old dial, 0 for the same answer every time and 1 for variety, was never
    true either; batching and floating-point order make two identical calls
    differ regardless. Run-to-run variance is measured by running the call
    again, which Exercise 1c does, not set by a parameter.
    """
    backend, resolved = _resolve(model)
    # A limit you set, not a property of the model. The Gemini models take about
    # a million tokens, so nobody would meet a wall by accident, and an exercise
    # about what happens at the edge needs an edge that can be reached. Saying so
    # in the argument is honest; hiding it behind a model name was not.
    if max_input_tokens is not None:
        if backend["count_tokens_url"]:
            n_tokens = count_tokens(model, f"{system}\n\n{user}")
            how = "input tokens"
        else:
            n_tokens = estimate_tokens(f"{system}\n\n{user}")
            how = "estimated input tokens, this backend cannot count exactly"
        if n_tokens > max_input_tokens:
            raise ContextTooLarge(
                f"{n_tokens:,} {how} exceeds the {max_input_tokens:,} you allowed "
                f"for '{model}'. Nothing was sent. Split the input into batches and "
                f"combine the answers, or raise the limit and see what it costs."
            )

    try:
        response = _client(backend).chat.completions.create(
            model=resolved,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        )
    except APIConnectionError as exc:
        # Loud, and never answered by another model in its place: a result
        # from a model the student did not name would silently falsify the
        # experiment. The connect timeout makes this arrive in seconds.
        example = next((n for n, (b, _t) in course.MODELS.items() if b is not backend), None)
        advice = "Try again later."
        if _others(backend):
            advice = (f"The models of {_others(backend)} are not affected: use one of "
                      "those" + (f", for example {example!r}," if example else "")
                      + " or try again later.")
        raise ModelError(
            f"{model} ({resolved}) failed: the {backend['name']} backend did not "
            f"answer ({exc}). It is unreachable or overloaded right now, and "
            f"nothing was sent to any other model. {advice}"
        ) from exc
    except Exception as exc:
        # Each engine words the refusal its own way: llama.cpp reports the error
        # type exceed_context_size_error, vLLM says "This model's maximum context
        # length is", and a LiteLLM proxy in front of vLLM keeps that text and
        # prefixes its own ContextWindowExceededError.
        if any(marker in str(exc) for marker in ("exceed_context_size",
                                                 "maximum context length is",
                                                 "ContextWindowExceededError")):
            # The engine counted the prompt and refused before generating
            # anything. Same meaning as the course's own cap, so it is the
            # same exception, and the engine's message carries the only exact
            # token count this kind of backend ever reports.
            raise ContextTooLarge(
                f"{model} ({resolved}) refused the prompt before generating "
                f"anything: {exc}"
            ) from exc
        raise ModelError(f"{model} ({resolved}) failed: {exc}") from exc

    usage = response.usage
    price = course.PRICES.get(model)
    cost = None
    if price:
        cost = (usage.prompt_tokens * price["input"]
                + usage.completion_tokens * price["output"]) / 1_000_000

    return {
        "text": response.choices[0].message.content or "",
        "model": resolved,
        "input_tokens": usage.prompt_tokens,
        "output_tokens": usage.completion_tokens,
        "cost_usd": cost,
    }


def compare(system, user, models=None):
    """
    Run the same prompt on two models and show what each one cost.

    Returns {name: result} so you can read both answers, which is the actual
    point. The table only tells you the price; whether the extra money bought a
    better answer is a judgement you make by reading them.

    `models` takes any two names that chat() accepts, so list_models() is
    where to find the pair you want side by side.
    """
    # No default pair. Choosing which two to put side by side is the exercise,
    # and a default would make that choice for the student silently.
    if not models or len(models) != 2:
        raise ModelError(
            "compare() needs exactly two model names, for example:\n"
            f"    llm.compare(system, user, models=({list(course.MODELS)[0]!r}, "
            f"{list(course.MODELS)[1]!r}))\n"
            "llm.list_models() prints every name you can use."
        )
    results = {name: chat(name, system, user) for name in models}

    print(f"{'model':<36}{'in':>8}{'out':>8}{'cost USD':>12}")
    print("-" * 64)
    for name, r in results.items():
        shown = "n/a" if r["cost_usd"] is None else f"{r['cost_usd']:.6f}"
        print(f"{name + ' (' + r['model'] + ')':<36}"
              f"{r['input_tokens']:>8}{r['output_tokens']:>8}{shown:>12}")

    names = list(results)
    costs = [results[n]["cost_usd"] for n in names]
    if all(c is not None for c in costs) and costs[0]:
        ratio = costs[1] / costs[0]
        if ratio >= 1:
            print(f"\n{names[1]} cost {ratio:.1f}x more for this prompt.")
        else:
            print(f"\n{names[1]} cost {1 / ratio:.1f}x less for this prompt.")
    else:
        print("\nNo per-token price is published for these models, so there is no "
              "bill to compare. Compare speed and answer quality instead.")
    print("Now read both answers. Was it worth it?")
    return results
