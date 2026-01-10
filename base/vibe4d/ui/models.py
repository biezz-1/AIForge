MODELS ={
"Standard":"claude-sonnet-4-5",
"Ultra":"claude-opus-4-5",









}

MODEL_OPTIONS =list (MODELS .keys ())

MODELS_REVERSE ={v :k for k ,v in MODELS .items ()}

DEFAULT_MODEL_INTERNAL ="claude-sonnet-4-5"
DEFAULT_MODEL_DISPLAY ="Standard"


def display_to_internal (display_name :str )->str :
    return MODELS .get (display_name ,display_name .lower ().replace (" ","-"))


def internal_to_display (internal_name :str )->str :
    return MODELS_REVERSE .get (internal_name ,DEFAULT_MODEL_DISPLAY )

