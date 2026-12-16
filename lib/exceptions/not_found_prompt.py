"""
not_fount_prompt
"""

class NotFoundPrompt(Exception):
    def __init__(self, msg):
        super(NotFoundPrompt, self).__init__(msg)
