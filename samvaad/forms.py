from django import forms

LANGUAGES = [
    ("en", "English"),
    ("hi", "Hindi"),
]

class TextInputForm(forms.Form):
    text = forms.CharField(
        widget=forms.Textarea(attrs={
            "class": "form-control",
            "rows": 4,
            "placeholder": "Type a message for the Deaf citizen..."
        })
    )
    language = forms.ChoiceField(
        choices=LANGUAGES,
        initial="en",
        widget=forms.Select(attrs={"class": "form-select"})
    )
