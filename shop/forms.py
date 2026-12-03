from django import forms


class AskForm(forms.Form):
    question = forms.CharField(label="Сұрақ", max_length=300, widget=forms.Textarea)
