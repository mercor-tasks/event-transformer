from utils.exceptions import BadRequestError


def validate_none(s, attr_name: str):
    if s is None:
        raise BadRequestError(f'{attr_name} cannot be None')


def validate_none_empty(s: str, attr_name: str):
    validate_none(s, attr_name)

    if len(s.strip()) == 0:
        raise BadRequestError(f'{attr_name} cannot be empty')


def validate_password(password: str):
    validate_none_empty(password, "password")

    if len(password) < 6 or len(password) > 20:
        raise BadRequestError(f'Password must be between 6 to 20 characters')


def validate_type(s, _type, attr_name: str):
    if not isinstance(s, _type):
        raise BadRequestError(f'{attr_name} must be of type {_type}')


def validate_match(s, possible_values: list, attr_name: str):
    if s not in possible_values:
        raise BadRequestError(f'{attr_name} must be one of {possible_values}')
