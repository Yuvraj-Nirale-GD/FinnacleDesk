"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re

# Pattern matches staff IDs: E or e followed by 3 digits, as a separate word
STAFF_ID_PATTERN = re.compile(r'\b[Ee]\d{3}\b')


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Find all staff IDs in the message
    matches = STAFF_ID_PATTERN.findall(text)
    
    if not matches:
        return None  # No staff IDs mentioned
    
    # Normalize asker_id to uppercase for comparison
    asker_id_upper = asker_id.upper()
    
    # Check if any match is a different employee's ID
    for match in matches:
        if match.upper() != asker_id_upper:
            return {
                "title": "Access denied",
                "reason": f"You can only view your own expense information. Questions about other employees' data are not permitted."
            }
    
    return None  # All mentioned IDs are the asker's own
