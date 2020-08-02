from copy import deepcopy

from django.utils.translation import ugettext_lazy as _
from drf_yasg import openapi


def get_string_response(responses: dict):
    responses_in_openapi_format = {}
    for key, val in responses.items():
        value_key = iter(val).__next__()
        responses_in_openapi_format[key] = openapi.Response(description=key,
                                                            schema=openapi.Schema(type=openapi.TYPE_OBJECT, properties={
                                                                value_key: openapi.Schema(type=openapi.TYPE_STRING,
                                                                                          default=val[value_key])}
                                                                                  )
                                                            )
    return responses_in_openapi_format


something_went_wrong_response = {"error": _("Something went wrong. Try again later.")}


_BASE_PARAM_SETTINGS = {
    'in_': openapi.IN_QUERY,
    'required': False
}

NUMBER_PARAM_SETTINGS = deepcopy(_BASE_PARAM_SETTINGS)
NUMBER_PARAM_SETTINGS.update({'type': openapi.TYPE_NUMBER})

STR_PARAM_SETTINGS = deepcopy(_BASE_PARAM_SETTINGS)
STR_PARAM_SETTINGS.update({'type': openapi.TYPE_STRING})

LIST_NUMBERS_PARAM_SETTINGS = deepcopy(_BASE_PARAM_SETTINGS)
LIST_NUMBERS_PARAM_SETTINGS.update({
    'type': openapi.TYPE_ARRAY,
    'items': openapi.Items(type=openapi.TYPE_NUMBER),
    'collection_format': 'multi',
})


class _BaseParameterClass(openapi.Parameter):
    def __init__(self, *args, **kwargs):
        super(_BaseParameterClass, self).__init__(*args, **dict(self.param_settings, **kwargs))


class NumberParameter(_BaseParameterClass):
    param_settings = NUMBER_PARAM_SETTINGS


class IdParameter(_BaseParameterClass):
    param_settings = NUMBER_PARAM_SETTINGS


class StrParameter(_BaseParameterClass):
    param_settings = STR_PARAM_SETTINGS


class ListNumbersParameters(_BaseParameterClass):
    param_settings = LIST_NUMBERS_PARAM_SETTINGS
