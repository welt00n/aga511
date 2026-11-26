import shlex

from lab import prompts


def shown(value):
    if value is None:
        return ""
    if isinstance(value, list):
        return ",".join(f"{item:g}" if isinstance(item, float) else str(item) for item in value)
    return str(value)


def answer_option(each):
    flags, settings = each["flags"], each["settings"]
    question = flags[-1].lstrip("-") + (f": {settings['help']}" if "help" in settings else "")
    default = shown(settings.get("default"))
    if settings.get("action") == "store_true":
        return [flags[-1]] if prompts.ask_yes(question) else []
    if "choices" in settings:
        answer = prompts.ask_choice(question, [(str(choice), "") for choice in settings["choices"]], default)
    else:
        answer = prompts.ask_value(question, default, settings.get("type", str))
    if answer == default:
        return []
    values = answer.split() if settings.get("nargs") == "+" else [answer]
    return values if not flags[0].startswith("-") else [flags[-1], *values]


def menu(commands):
    name = prompts.ask_choice("What do you want to do?",
                              [(name, details["description"]) for name, details in commands.items()], "test")
    options = commands[name]["options"]
    advanced = any(each["advanced"] for each in options) and prompts.ask_yes("Change the advanced options too?")
    argv = [name]
    for each in options:
        if advanced or not each["advanced"]:
            argv += answer_option(each)
    print(f"\n→ python main.py {shlex.join(argv)}\n")
    return argv
