"""Display metadata only: package IDs, executables and arguments stay intact."""
from shelldeck_i18n import translate


def backend_package_text(package, language):
    package_id = package.package_id
    label = package.label
    reason = package.reason
    if package_id == "pywinpty":
        label = translate("backend.label_winpty", language)
        reason = translate("backend.reason_winpty", language)
    elif package_id == "Microsoft.PowerShell":
        reason = translate("backend.reason_pwsh", language)
    elif package_id == "Git.Git":
        reason = translate("backend.reason_git", language)
    elif package_id == "Microsoft.WSL":
        label = translate("backend.label_wsl", language)
        reason = translate("backend.reason_wsl", language)
    elif package_id in ("zsh", "fish"):
        reason = translate("backend.reason_shell", language)
    return label, reason
