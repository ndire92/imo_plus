import json
from django.shortcuts import get_object_or_404, render, redirect
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.core.paginator import Paginator
from functools import wraps
from django.db.models import Count, Sum

from accounts.forms import SliderForm
from properties.models import Property, Slider

User = get_user_model()  # ✅ ton CustomUser


# --- Inscription ---
def signup_view(request):
    if request.method == "POST":
        username = request.POST['username']
        email = request.POST['email']
        password1 = request.POST['password1']
        password2 = request.POST['password2']

        if password1 != password2:
            messages.error(request, "Les mots de passe ne correspondent pas.")
        elif User.objects.filter(username=username).exists():
            messages.error(request, "Ce nom d’utilisateur est déjà pris.")
        else:
            user = User.objects.create_user(username=username, email=email, password=password1)
            user.role = 'user'  # 👤 par défaut
            user.save()
            messages.success(request, "Compte créé avec succès. Connectez-vous.")
            return redirect('accounts:login')

    return render(request, 'accounts/register.html')


# --- Connexion ---
def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)

            # ✅ redirection selon le rôle
            if (hasattr(user, "is_admin") and user.is_admin) or user.is_superuser:
                return redirect('accounts:dashboard')  # admin
            else:
                return redirect('accounts:dashboard')  # user normal

        else:
            messages.error(request, "Identifiants incorrects.")
    return render(request, 'accounts/login.html')


# --- Déconnexion ---
@login_required
def logout_view(request):
    logout(request)
    messages.success(request, "Déconnexion réussie.")
    return redirect('accounts:login')


# --- Vérification propriétaire/admin ---
def owner_or_admin_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        obj = get_object_or_404(Slider, pk=kwargs.get('pk'))  # ✅ ici on récupère bien l’objet
        if request.user.is_admin() or obj.owner == request.user:
            return view_func(request, *args, **kwargs)
        return HttpResponseForbidden("Vous n'avez pas la permission d'accéder à cette page.")
    return _wrapped_view


# --- Tableau de bord ---


@login_required
def dashboard(request):
    user = request.user

    # --- 🔹 L'administrateur voit tout, l'utilisateur voit ses biens uniquement ---
    if (hasattr(user, "is_admin") and user.is_admin) or user.is_superuser:
        properties = Property.objects.all().order_by('-created_at')
        sliders = Slider.objects.all().order_by('-created_at')
    else:
        properties = Property.objects.filter(owner=user).order_by('-created_at')
        sliders = Slider.objects.filter(owner=user).order_by('-created_at')

    # --- 📊 Statistiques ---
    total_vente = properties.filter(offer_type='sale').count()
    total_location = properties.filter(offer_type='rent').count()
    total_biens = properties.count()

    # --- 📈 Répartition des biens par ville ---
    properties_by_city = (
        properties.values('city')
        .annotate(total=Count('id'))
        .order_by('-total')[:6]
    )

    city_labels = [p['city'] for p in properties_by_city]
    city_counts = [p['total'] for p in properties_by_city]

    # --- 🗺️ Données pour la carte Leaflet ---
    property_locations = []
    for prop in properties:
        if prop.latitude and prop.longitude:
            property_locations.append({
                'title': prop.title,
                'price': float(prop.price) if prop.price else 0,
                'lat': prop.latitude,
                'lng': prop.longitude,
                'city': prop.city,
                'offer_type': prop.offer_type,  # 🔹 important pour différencier Vente / Location
            })

    # --- 📄 Pagination ---
    paginator_properties = Paginator(properties, 6)
    paginator_sliders = Paginator(sliders, 3)

    page_number_properties = request.GET.get('page_properties')
    page_number_sliders = request.GET.get('page_sliders')

    context = {
    'properties': paginator_properties.get_page(page_number_properties),
    'sliders': paginator_sliders.get_page(page_number_sliders),
    'city_labels': json.dumps(city_labels),
    'city_counts': json.dumps(city_counts),
    'property_locations': json.dumps(property_locations),
   
    'total_vente': total_vente,
    'total_location': total_location,
    'total_biens': total_biens,
}



    return render(request, 'accounts/dashboard.html', context)




# --- Liste des sliders ---
@login_required
def slider_list(request):
    # 🔒 Seuls les administrateurs peuvent voir cette page
    if not request.user.is_admin():
        return HttpResponseForbidden("⛔ Accès refusé : seuls les administrateurs peuvent gérer les sliders.")

    sliders = Slider.objects.all()
    return render(request, 'accounts/slider_list.html', {'sliders': sliders})


# --- Ajout slider ---
@login_required
def slider_add(request):
    if not request.user.is_admin():
        return HttpResponseForbidden("⛔ Accès refusé : seuls les administrateurs peuvent ajouter un slider.")

    if request.method == 'POST':
        form = SliderForm(request.POST, request.FILES)
        if form.is_valid():
            slider = form.save(commit=False)
            slider.owner = request.user
            slider.save()
            messages.success(request, "✅ Slider ajouté avec succès.")
            return redirect('properties:property_list')
    else:
        form = SliderForm()

    return render(request, 'accounts/slider_form.html', {'form': form})


# --- Modification slider ---
@login_required
def slider_edit(request, pk):
    slider = get_object_or_404(Slider, pk=pk)

    if not request.user.is_admin():
        return HttpResponseForbidden("⛔ Accès refusé : seuls les administrateurs peuvent modifier un slider.")

    if request.method == 'POST':
        form = SliderForm(request.POST, request.FILES, instance=slider)
        if form.is_valid():
            form.save()
            messages.success(request, "✅ Slider modifié avec succès.")
            return redirect('properties:property_list')
    else:
        form = SliderForm(instance=slider)

    return render(request, 'accounts/slider_form.html', {'form': form})


# --- Suppression slider ---
@login_required
def slider_delete(request, pk):
    slider = get_object_or_404(Slider, pk=pk)

    if not request.user.is_admin():
        return HttpResponseForbidden("⛔ Accès refusé : seuls les administrateurs peuvent supprimer un slider.")

    slider.delete()
    messages.success(request, "✅ Slider supprimé avec succès.")
    return redirect('properties:property_list')
