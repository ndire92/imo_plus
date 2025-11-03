from django.contrib import admin
from .models import Property, PropertyImage, Slider


# -----------------------------
# 🖼️ Inline pour les images
# -----------------------------
class PropertyImageInline(admin.TabularInline):
    """Permet d’ajouter plusieurs images directement depuis la fiche du bien."""
    model = PropertyImage
    extra = 1  # nombre de champs d’images vides à afficher
    fields = ['image']
    verbose_name = "Image de la propriété"
    verbose_name_plural = "Galerie d’images"


# -----------------------------
# 🏠 Admin des propriétés
# -----------------------------
@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    list_display = ('title', 'city', 'property_type', 'offer_type', 'price', 'owner', 'created_at')
    list_filter = ('property_type', 'offer_type', 'city', 'created_at')
    search_fields = ('title', 'city', 'address', 'owner__username')
    ordering = ('-created_at',)
    inlines = [PropertyImageInline]

    # 🧠 Affiche uniquement les biens du propriétaire connecté, sauf admin
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser or getattr(request.user, 'is_admin', lambda: False)():
            return qs  # admin principal → voit tout
        return qs.filter(owner=request.user)  # utilisateur normal → voit seulement ses biens

    # ⚙️ Définit automatiquement le propriétaire lors de la création
    def save_model(self, request, obj, form, change):
        if not obj.pk:
            obj.owner = request.user
        super().save_model(request, obj, form, change)


# -----------------------------
# 🎞️ Admin des sliders
# -----------------------------
@admin.register(Slider)
class SliderAdmin(admin.ModelAdmin):
    list_display = ('title', 'owner', 'active', 'created_at')
    list_filter = ('active', 'created_at')
    search_fields = ('title', 'owner__username')
    ordering = ('-created_at',)

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser or getattr(request.user, 'is_admin', lambda: False)():
            return qs
        return qs.filter(owner=request.user)

    def save_model(self, request, obj, form, change):
        if not obj.pk:
            obj.owner = request.user
        super().save_model(request, obj, form, change)


# -----------------------------
# 🖼️ Admin séparé pour les images
# -----------------------------
@admin.register(PropertyImage)
class PropertyImageAdmin(admin.ModelAdmin):
    list_display = ('property', 'image')
    search_fields = ('property__title',)
    list_select_related = ('property',)
