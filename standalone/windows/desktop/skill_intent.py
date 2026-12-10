"""Bounded semantic commands; intent recognition belongs to the host model."""
from actions import INTERACTIONS

COMMANDS=set(INTERACTIONS)|{'show','hide','status','cancel','exit','chat','forget','sound_on','sound_off'}

def validate(value,require_pet=True):
    if not isinstance(value,dict) or set(value)-{'pet','command','conversation','continue'}:
        raise ValueError('Invalid intent fields')
    if value.get('command') not in COMMANDS:raise ValueError('Unsupported command')
    pet=value.get('pet')
    if pet not in ('mikan','doubao') and (require_pet or pet is not None):raise ValueError('Unknown pet')
    if 'continue' in value and type(value['continue']) is not bool:raise ValueError('Invalid continuation')
    if 'conversation' in value:
        import re
        token=value['conversation']
        if not isinstance(token,str) or not re.fullmatch('[0-9a-f]{32}',token):raise ValueError('Invalid conversation token')
    if not pet and not value.get('continue') and value['command']!='forget':raise ValueError('Pet is required')
    if (not pet or value.get('continue') or value['command'] in ('chat','forget')) and not value.get('conversation'):
        raise ValueError('Conversation token is required')
    return dict(value)
