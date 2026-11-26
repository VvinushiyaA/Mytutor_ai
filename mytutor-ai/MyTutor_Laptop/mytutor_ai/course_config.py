"""
BFH backends: Google Gemini for the main notebooks, plus the TI inference
proxy, which serves open-weight models on the school's own hardware. The key
cell for the proxy stands at the top of every notebook, because each notebook
has to stand on its own; in 01 to 03 the key is used for one probe and nothing
else, and notebook 04 is where the open-weight models are the lesson.

Everything that can change during the semester lives here: the endpoints, the
model names and the prices. `llm.py` reads them and hardcodes none of
them, so a model retired mid-semester is a one-line edit in this file and every
notebook keeps working untouched.
"""

NAME = "BFH"

# A backend is a dict: where it lives, which environment variable holds its
# key, whether raw model ids are allowed, and where exact token counting lives.
# count_tokens_url means a Gemini-style countTokens endpoint (text-parts JSON
# body, key as query parameter); a backend with a different counting API needs
# code in llm.py, not just a URL here. None means the backend cannot count.
GEMINI = {
    "key_help": (
        "This key comes with the course and is delivered in the .env file\n"
        "next to llm.py. If it is missing on the course server, tell the\n"
        "instructor rather than trying to fix it. Running on your own\n"
        "machine? See 99_running_at_home_v7.ipynb."
    ),
    "name": "Google Gemini",
    "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
    "api_key_env": "BFH_GOOGLE_API_KEY",
    "count_tokens_url": "https://generativelanguage.googleapis.com/v1beta/models/{model}:countTokens",
    # None: the backend cannot say what each of its models is for.
    "model_info_url": None,
    # On Gemini only the ids listed in MODELS below are accepted, so a typo
    # fails loudly with the list of valid names instead of reaching the API.
    "allow_any_model": False,
}

CLUSTER = {
    "key_help": (
        "This one is yours, not the course's. Create it at\n"
        "https://access.mlmp.ti.bfh.ch with your BFH login, copy the key that\n"
        "starts with sk-, and paste it into the key cell near the top of any\n"
        "notebook. A key from the old site inference.mlmp.ti.bfh.ch no longer\n"
        "works: the proxy moved on 23.10.2026, fetch a new one."
    ),
    "name": "open-weight cluster",
    "base_url": "https://inference.proxy.ti.bfh.ch",
    "api_key_env": "BFH_LLM_API_KEY",
    # The proxy exposes no token-counting endpoint. llm.estimate_tokens() is
    # the answer, and llm.count_tokens() says so rather than failing obscurely.
    "count_tokens_url": None,
    # LiteLLM's per-model listing, whose "mode" says what a model is for (chat,
    # embedding, rerank, ...). llm.list_models() uses it to separate the chat
    # models from the rest.
    "model_info_url": "https://inference.proxy.ti.bfh.ch/model/info",
    # The point of this backend: pick your own open-weight model and see what
    # changes. llm.list_models() shows the menu; pass any id it prints.
    "allow_any_model": True,
}

BACKENDS = [GEMINI, CLUSTER]

# The models this course offers, keyed by the name you actually type. There is no
# nickname layer: a student who learns "gemini-3.7-flash" here can use that name
# anywhere afterwards, and a made-up alias would only have to be unlearned.
#
# All four are text models. The backend also serves image, video, speech and
# embedding models, and those are not listed here, so they cannot be reached:
# passing one to chat() fails in a way that teaches nothing.
#
# Nothing in these names says which is cheap or which is good. That is the point.
# Every call returns cost_usd, so it is measured rather than assumed.
MODELS = {
    "gemini-3.1-flash-lite":  (GEMINI, "gemini-3.1-flash-lite"),
    "gemini-3.1-pro-preview": (GEMINI, "gemini-3.1-pro-preview"),
    "gemini-3.5-flash-lite":  (GEMINI, "gemini-3.5-flash-lite"),
    "gemini-3.7-flash":       (GEMINI, "gemini-3.7-flash"),
}

# The cluster takes any model id it serves, so nothing is listed above.
# llm.list_models() prints the menu and every name on it works.
#
# These are the cluster's chat models that answered a probe on 03.10.2026, so
# they are the ids a notebook may name in its own code. Not a menu and not a
# limit: the repository's separation check reads this list, so that a real id
# written into a cell is accepted and a typo or a retired id is still reported.
# deepseek-v4.1-flash is listed by the cluster but failed with a server error,
# so it stays out until it answers.
CLUSTER_MODELS = [
    "gemma-4-26b",
    "gpt-oss:120b",
    "qwen3.8-27b",
    "apertus-v1.5-8b",
    "qwen3.8-flash-next",
]

# The one cluster model the key cells ask, to tell a student whether their key
# works. It lives here and not in the notebooks, so when the cluster retires it
# the fix is this one line: no notebook changes, no version bump, and no new
# file lands in a student's folder.
CLUSTER_PROBE_MODEL = "gemma-4-26b"

# The cluster model the judge in notebook 04, Exercise 3.3, runs on. It lives here for the
# same reason as the probe: when the cluster retires it, this line changes and the
# notebook does not.
CLUSTER_JUDGE_MODEL = "gpt-oss:120b"

# No model here has a small context window: they all take about a million tokens,
# so a student would never meet the wall by accident. The wall is taught with the
# max_input_tokens argument to chat() instead, which is honest about the limit
# being one we impose rather than a property of some mystery model.
MAX_INPUT_TOKENS = {}

# USD per million tokens, checked against ai.google.dev/gemini-api/docs/pricing
# on 2 September 2026, keyed by the same names as MODELS. These move, so a
# printed cost is an estimate, not an invoice.
#
# The cluster is self-hosted and publishes no per-token price, so its models have
# no entry and chat() returns cost_usd = None for them.
PRICES = {
    "gemini-3.1-flash-lite":  {"input": 0.25, "output": 1.50},
    "gemini-3.1-pro-preview": {"input": 2.00, "output": 12.00},
    "gemini-3.5-flash-lite":  {"input": 0.30, "output": 2.50},
    # Promotional, and it DOUBLES on 1 January 2027 to 1.50 and 7.50. The course
    # ends in December so these are right for it, but a cost a student computes
    # here stops being true three weeks after the exam.
    "gemini-3.7-flash":       {"input": 0.75, "output": 3.75},
}
