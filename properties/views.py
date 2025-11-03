# properties/views.py
from django.shortcuts import render
from django.core.paginator import Paginator
from .models import Property
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Property,Slider,PropertyImage
from .forms import PropertyForm,PropertyImageForm
from django.core.mail import send_mail
from django.contrib import messages




def property_list(request):
    sliders = Slider.objects.all()
    query = Property.objects.all().order_by('-created_at')

    # --- Filtres existants ---
    city = request.GET.get('city')
    type_ = request.GET.get('type')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    offer = request.GET.get('offer')  # 🆕 Nouveau filtre : vente ou location

    if city:
        query = query.filter(city__icontains=city)
    if type_:
        query = query.filter(property_type=type_)
    if min_price:
        query = query.filter(price__gte=min_price)
    if max_price:
        query = query.filter(price__lte=max_price)
    if offer in ['sale', 'rent']:
        query = query.filter(offer_type=offer)  # 🆕

    # --- Pagination ---
    paginator = Paginator(query, 6)
    page_number = request.GET.get('page')
    properties = paginator.get_page(page_number)

    return render(
        request,
        'properties/property_list.html',
        {
            'properties': properties,
            'sliders': sliders,
            'city': city,
            'type_': type_,
            'min_price': min_price,
            'max_price': max_price,
            'offer': offer,  # 🆕 On passe l’état du filtre au template
        }
    )

@login_required
def property_create(request):
    if request.method == 'POST':
        form = PropertyForm(request.POST)
        image_form = PropertyImageForm(request.POST, request.FILES)

        files = request.FILES.getlist('image')  # ✅ nom du champ correct

        if form.is_valid():
            prop = form.save(commit=False)
            prop.owner = request.user
            prop.save()

            # ✅ Enregistre toutes les images uploadées
            for f in files:
                PropertyImage.objects.create(property=prop, image=f)

            return redirect('properties:property_detail', pk=prop.pk)
    else:
        form = PropertyForm()
        image_form = PropertyImageForm()

    return render(request, 'properties/property_form.html', {
        'form': form,
        'image_form': image_form
    })

def delete_image(request, pk):
    """
    Supprime une image spécifique d’un bien immobilier.
    Seul le propriétaire ou l’admin peut le faire.
    """
    image = get_object_or_404(PropertyImage, pk=pk)

    # Vérification d’autorisation
    if image.property.owner != request.user and not request.user.is_superuser and not request.user.is_admin():
        messages.error(request, "Vous n’avez pas la permission de supprimer cette image.")
        return redirect('accounts:dashboard')

    # Suppression du fichier et de l’objet
    image.delete()
    messages.success(request, "Image supprimée avec succès.")
    return redirect('properties:property_edit', pk=image.property.id)
@login_required
def property_edit(request, pk):
    property = get_object_or_404(Property, pk=pk, owner=request.user)
    form = PropertyForm(request.POST or None, instance=property)
    image_form = PropertyImageForm(request.POST or None, request.FILES or None)

    # 🔹 Récupère les images existantes
    images = property.images.all()

    if request.method == 'POST':
        if form.is_valid():
            property = form.save()

            # 🔹 Ajoute les nouvelles images si présentes
            files = request.FILES.getlist('images')
            for f in files:
                PropertyImage.objects.create(property=property, image=f)

            return redirect('properties:property_detail', pk=property.pk)

    return render(request, 'properties/property_form.html', {
        'form': form,
        'image_form': image_form,
        'property': property,
        'images': images,  # 🔹 On passe les images existantes au template
    })


@login_required
def property_delete(request, pk):
    property = get_object_or_404(Property, pk=pk, owner=request.user)
    if request.method == 'POST':
        property.delete()
        return redirect('properties:property_list')
    return render(request, 'properties/property_confirm_delete.html', {'property': property})



def property_detail(request, pk):
    property = get_object_or_404(Property, pk=pk)
    images = property.images.all()  # ✅ Récupère toutes les images liées
    return render(request, 'properties/property_detail.html', {
        'property': property,
        'images': images
    })

def delete_image(request, pk):
    """Supprimer une image d’un bien"""
    image = get_object_or_404(PropertyImage, pk=pk)
    
    # Sécurité : l’utilisateur doit être le propriétaire de l’image
    if image.property.owner != request.user:
        messages.error(request, "Vous n’avez pas l’autorisation de supprimer cette image.")
        return redirect('accounts:dashboard')

    image.delete()
    messages.success(request, "Image supprimée avec succès.")
    return redirect('properties:property_edit', pk=image.property.pk)  # ✅ bon nom

@login_required
def contact_agent(request, pk):
    property = get_object_or_404(Property, pk=pk)
    if request.method == 'POST':
        message = request.POST.get('message')
        send_mail(
            subject=f"Nouveau message concernant : {property.title}",
            message=message,
            from_email=request.user.email,
            recipient_list=[property.owner.email],
            fail_silently=False,
        )
        messages.success(request, "Votre message a été envoyé à l’agent.")
    return redirect('properties:property_detail', pk=pk)

# Estimation view

def estimation(request):
    estimation_result = None

    if request.method == "POST":
        surface = float(request.POST.get("surface", 0))
        city = request.POST.get("city")
        offer_type = request.POST.get("offer_type")

        # Exemple simple de calcul d'estimation
        base_price = 700000  # prix moyen au m² (par défaut)
        if city.lower() in ["dakar", "almadies", "mermoz"]:
            base_price = 1200000
        elif city.lower() in ["pikine", "guédiawaye"]:
            base_price = 450000
        elif city.lower() in ["thies", "rufisque"]:
            base_price = 600000

        total_price = base_price * surface

        if offer_type == "rent":
            total_price = total_price / 200  # estimation mensuelle location

        estimation_result = round(total_price)

    return render(request, "pages/estimation.html", {"estimation_result": estimation_result})




def construction(request):
    return render(request, 'pages/construction.html')

def conseils_juridiques(request):
    return render(request, 'pages/conseils_juridiques.html')


def about(request):
    return render(request, 'pages/about.html')


def contact(request):
    success = False

    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        subject = request.POST.get('subject')
        message = request.POST.get('message')

        full_message = f"Message de {name} ({email}) :\n\n{message}"

        send_mail(
            subject=subject,
            message=full_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=['contact@immoplus.sn'],
        )
        success = True

    return render(request, 'pages/contact.html', {'success': success})