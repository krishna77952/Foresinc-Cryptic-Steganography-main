from django import forms

class EncryptForm(forms.Form):
    message = forms.CharField(widget=forms.Textarea, label="Secret Message")
    image = forms.ImageField(label="Cover Image")
    keyword = forms.CharField(widget=forms.PasswordInput, label="Keyword")

class DecryptForm(forms.Form):
    image = forms.ImageField(label="Stego Image")
    keyword = forms.CharField(widget=forms.PasswordInput, label="Keyword")

class WatermarkForm(forms.Form):
    image = forms.ImageField(label="Base Image (.jpg/.jpeg/.png/.webp)")
    watermark_image = forms.ImageField(label="Watermark Image (optional)", required=False)
    text = forms.CharField(label="Watermark Text (optional)", required=False)
    POSITION_CHOICES = [
        ("top-left", "Top Left"),
        ("top-right", "Top Right"),
        ("center", "Center"),
        ("bottom-left", "Bottom Left"),
        ("bottom-right", "Bottom Right"),
    ]
    position = forms.ChoiceField(choices=POSITION_CHOICES, initial="bottom-right")
    opacity = forms.IntegerField(min_value=0, max_value=100, initial=40, help_text="Transparency 0-100%")
    scale = forms.IntegerField(min_value=1, max_value=400, initial=25, help_text="Watermark size as % of base width")
