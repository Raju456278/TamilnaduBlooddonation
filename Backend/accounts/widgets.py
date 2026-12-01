from django.forms.widgets import ClearableFileInput


class ProfilePictureClearableFileInput(ClearableFileInput):
    template_name = 'accounts/widgets/profile_picture_input.html'
    initial_text = 'Current photo'
    input_text = 'Choose photo'
    clear_checkbox_label = 'Clear'
