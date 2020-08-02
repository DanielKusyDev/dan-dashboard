from contextlib import nullcontext

import pytest

from common import services


class TestService(object):
    def __init__(self, many):
        self.many = many

    @services.single_instance_only
    def foo(self):
        pass


@pytest.mark.parametrize("many, decorator", [
    (True, nullcontext),
    (False, services.ServiceError)
])
def test_single_instance_only_decorator(many, decorator):
    TestService(True)
