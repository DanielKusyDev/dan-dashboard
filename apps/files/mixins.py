class MaxFileSizeViewMixin:
    max_size = None

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["max_file_size"] = self.max_size
        return context
