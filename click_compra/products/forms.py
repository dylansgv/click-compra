from django import forms
from .models import Product
from .models import Message


class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ['text']
        widgets = {
            'text': forms.Textarea(attrs={'rows':3, 'class':'form-control', 'placeholder':'Escribe tu mensaje...'}),
        }

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['categoria', 'nombre', 'descripcion', 'precio', 'stock', 'foto', 'activo']
        widgets = {
            'descripcion': forms.Textarea(attrs={'rows': 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            existing = field.widget.attrs.get('class', '')
            field.widget.attrs['class'] = (existing + ' form-control').strip()