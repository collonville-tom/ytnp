"""Custom Django test runner ensuring discovery from BASE_DIR regardless of cwd."""

from django.conf import settings
from django.test.runner import DiscoverRunner


class ChannelManagerTestRunner(DiscoverRunner):
    """Discover tests under channel_manager/ even when invoked from repo root."""

    def build_suite(self, test_labels=None, **kwargs):
        resolved_labels = test_labels or [str(settings.BASE_DIR)]
        return super().build_suite(test_labels=resolved_labels, **kwargs)
