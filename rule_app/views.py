import json

from django.http import JsonResponse
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.csrf import csrf_exempt

from utils.db_query import _get_obj_by_id
from utils.decorators import handle_exception
from utils.exceptions import (BadRequestError, ForbiddenError,
                              MethodNotAllowedError, NotFoundError)
from utils.utils import _gen_uuid
from utils.validators import (validate_match, validate_none,
                              validate_none_empty, validate_type)

from ._transform import validate_and_transform_payload
from .models import Rule

RESPONSE_OK = {
    'message': 'ok',
}
RULE_MODES = [
    'KEEP_ALL',
    'KEEP_ONLY',
]
RULE_ACTIONS = [
    'UPPERCASE',
    'LOWERCASE',
    'SET_VALUE',
]


def wrap_get_db_obj_bad_request(model, _id: str | int):
    try:
        return _get_obj_by_id(model, _id)
    except NotFoundError as e:
        raise BadRequestError(e.message)


@method_decorator([csrf_exempt, handle_exception],
                  name='dispatch')
class CrudView(View):

    def __init__(self, model, enabled_methods=['GET', 'POST', 'PUT', 'DELETE'], **kwargs):
        super().__init__(**kwargs)
        self.model = model
        self.get_enabled = 'GET' in enabled_methods
        self.post_enabled = 'POST' in enabled_methods
        self.put_enabled = 'PUT' in enabled_methods
        self.delete_enabled = 'DELETE' in enabled_methods

    def get(self, request):
        if not self.get_enabled:
            raise MethodNotAllowedError(f'{request.method} not allowed')

        _id = request.GET.get('id')
        obj = _get_obj_by_id(self.model, _id)
        return JsonResponse(obj._to_json())

    def post(self, request):
        if not self.post_enabled:
            raise MethodNotAllowedError(f'{request.method} not allowed')

        body = json.loads(request.body)
        model_obj = self.model(**body)
        model_obj.save()
        return JsonResponse(model_obj._to_json())

    def put(self, request):
        if not self.put_enabled:
            raise MethodNotAllowedError(f'{request.method} not allowed')

    def delete(self, request):
        if not self.delete_enabled:
            raise MethodNotAllowedError(f'{request.method} not allowed')


@method_decorator([csrf_exempt, handle_exception],
                  name='dispatch')
class RulesView(CrudView):

    def __init__(self,  **kwargs):
        super().__init__(Rule, ['GET', 'POST'], **kwargs)

    def validate_transform_item(self, transform):
        validate_type(transform, dict, "Transform Item")

        original_key = transform.get('original_key')
        updated_key = transform.get('updated_key')
        action = transform.get('action')
        value = transform.get('value')

        validate_none_empty(updated_key, "updated_key")
        validate_none_empty(action, "action")
        validate_match(action, RULE_ACTIONS, 'action')

        if action != 'SET_VALUE':
            validate_none_empty(original_key, "original_key")

        if action == 'SET_VALUE':
            validate_none(value, "value in SET_VALUE action")

    def validate_rule_payload(self, payload: dict):
        mode = payload.get('mode')
        validate_none_empty(mode, "Mode")
        validate_match(mode, RULE_MODES, "Mode")

        transforms = payload.get('transforms')
        validate_none(transforms, 'Transforms')
        validate_type(transforms, list, "Transforms")

        for item in transforms:
            self.validate_transform_item(item)

    def post(self, request):
        body = json.loads(request.body)
        name = body.get('name')
        transformer_payload = body.get('transformer_payload')

        validate_none_empty(name, "Rule name")
        validate_type(transformer_payload, dict, "Rule payload")

        self.validate_rule_payload(transformer_payload)

        transformer_payload_dumped = json.dumps(transformer_payload)
        rule = Rule.objects.create(
            name=name,
            transformer_payload=transformer_payload_dumped,
        )
        return JsonResponse(rule._to_json())


@method_decorator([csrf_exempt, handle_exception],
                  name='dispatch')
class TransformView(CrudView):

    def __init__(self,  **kwargs):
        super().__init__(Rule, ['GET', 'POST'], **kwargs)

    def validate_rule_payload(self, payload: dict):
        pass

    def post(self, request):
        """
        TODO: Incomplete implementation. This should transform the events.
        """
        body = json.loads(request.body)

        rule_id = body.get('ruleId')
        payload = body.get('payload')

        # Convert payload to json

        transformed_payload = validate_and_transform_payload(
            payload, None, None)

        return JsonResponse(transformed_payload)
