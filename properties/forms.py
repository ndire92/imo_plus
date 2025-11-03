from django import forms
from .models import Property,PropertyImage



class PropertyForm(forms.ModelForm):
    class Meta:
        model = Property
        fields = [
            'title',
            'description',
            'property_type',
            'offer_type',
            'price',
            'city',
            'address',
            'bedrooms',
            'bathrooms',
            'area',
            'latitude',
            'longitude',
        ]

        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'border p-2 rounded-lg w-full focus:ring-2 focus:ring-blue-500',
                'placeholder': 'Titre du bien (ex: Maison à vendre à Dakar)',
            }),
            'description': forms.Textarea(attrs={
                'class': 'border p-2 rounded-lg w-full focus:ring-2 focus:ring-blue-500',
                'placeholder': 'Décrivez le bien...',
            }),
            'property_type': forms.Select(attrs={
                'class': 'border p-2 rounded-lg w-full focus:ring-2 focus:ring-blue-500',
            }),
            'offer_type': forms.Select(attrs={
                'class': 'border p-2 rounded-lg w-full focus:ring-2 focus:ring-blue-500',
                 }),
            'price': forms.NumberInput(attrs={
                'class': 'border p-2 rounded-lg w-full focus:ring-2 focus:ring-blue-500',
                'placeholder': 'Prix en FCFA',
            }),
            'address': forms.TextInput(attrs={
                'class': 'border p-2 rounded-lg w-full focus:ring-2 focus:ring-blue-500',
                'placeholder': 'Adresse complète',
            }),
            'city': forms.TextInput(attrs={
                'class': 'border p-2 rounded-lg w-full focus:ring-2 focus:ring-blue-500',
                'placeholder': 'Ville',
            }),
            'bedrooms': forms.NumberInput(attrs={
                'class': 'border p-2 rounded-lg w-full focus:ring-2 focus:ring-blue-500',
                'placeholder': 'Nombre de chambres',
            }),
            'bathrooms': forms.NumberInput(attrs={
                'class': 'border p-2 rounded-lg w-full focus:ring-2 focus:ring-blue-500',
                'placeholder': 'Nombre de salles de bain',
            }),
            'area': forms.NumberInput(attrs={
                'class': 'border p-2 rounded-lg w-full focus:ring-2 focus:ring-blue-500',
                'placeholder': 'Surface en m²',
            }),
            'latitude': forms.NumberInput(attrs={
                'class': 'border p-2 rounded-lg w-full focus:ring-2 focus:ring-blue-500',
                'placeholder': 'Ex : 14.7167'
            }),
            'longitude': forms.NumberInput(attrs={
                'class': 'border p-2 rounded-lg w-full focus:ring-2 focus:ring-blue-500',
                'placeholder': 'Ex : -17.4677'
            }),
        }




# ✅ Définir d'abord le widget personnalisé
class MultiFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True

# ✅ Puis définir le formulaire d’image
class PropertyImageForm(forms.ModelForm):
    image = forms.ImageField(widget=MultiFileInput(attrs={'multiple': True}))

    class Meta:
        model = PropertyImage
        fields = ['image']


class EstimationForm(forms.Form):
    PROPERTY_TYPES = [
        ('house', 'Maison'),
        ('apartment', 'Appartement'),
        ('land', 'Terrain'),
    ]
    OFFER_TYPES = [
        ('sale', 'Vente'),
        ('rent', 'Location'),
    ]

    title = forms.CharField(label="Titre (ex: Maison 3 ch Dakar)", max_length=200)
    property_type = forms.ChoiceField(choices=PROPERTY_TYPES, label="Type de bien")
    offer_type = forms.ChoiceField(choices=OFFER_TYPES, label="Vente / Location")
    city = forms.CharField(label="Ville", max_length=100)
    area = forms.IntegerField(label="Surface (m²)")
    bedrooms = forms.IntegerField(label="Chambres", min_value=0, required=False)
    bathrooms = forms.IntegerField(label="Salles de bain", min_value=0, required=False)
    condition = forms.ChoiceField(label="Etat", choices=[('neuf','Neuf'),('bon','Bon état'),('a_renover','À rénover')], required=False)
    email = forms.EmailField(label="Votre e-mail")
    phone = forms.CharField(label="Téléphone", required=False)
    message = forms.CharField(widget=forms.Textarea, required=False)

class QuoteForm(forms.Form):
    name = forms.CharField(label="Nom", max_length=120)
    email = forms.EmailField(label="Email")
    phone = forms.CharField(label="Téléphone", required=False)
    service = forms.CharField(label="Service souhaité", initial="Construction / Rénovation")
    message = forms.CharField(widget=forms.Textarea, required=True)
