"""Render structured integration results without changing the system operations."""
from shelldeck_i18n import translate


def integration_result_text(result, language):
    message = translate(result.message_key, language) if result.message_key else result.message
    details = result.details
    if result.detail_command:
        details = result.detail_output + "\n\n" + translate("integration.permissions", language).format(command=result.detail_command)
    return message, details
