from django.contrib import admin
from django.utils.html import format_html
from .models import Category, Product, ContactMessage, Order, OrderItem

class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "thumbnail_preview")
    prepopulated_fields = {"slug": ("name",)}

    def thumbnail_preview(self, obj):
        if obj.thumbnail:
            return format_html('<img src="{}" width="50" height="50" style="object-fit:cover; border-radius:5px;" />', obj.thumbnail.url)
        return "-"
    thumbnail_preview.short_description = "Thumbnail"

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["name", "price", "stock", "available", "created", "updated"]
    list_filter = ["available", "created", "updated"]
    prepopulated_fields = {"slug": ("name",)}

admin.site.register(Category, CategoryAdmin) 

@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'subject', 'created_at')
    search_fields = ('name', 'email', 'subject')
    ordering = ('-created_at',)

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    raw_id_fields = ['product']
    readonly_fields = ['get_cost']
    extra = 0
    
    def get_cost(self, obj):
        return obj.get_cost()
    get_cost.short_description = 'Total Cost'

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'first_name', 'last_name', 'email', 'status', 'paid', 'created', 'updated', 'get_total_cost']
    list_filter = ['status', 'paid', 'created', 'updated']
    search_fields = ['first_name', 'last_name', 'email']
    list_editable = ['status', 'paid']
    inlines = [OrderItemInline]
    readonly_fields = ['created', 'updated', 'get_total_cost']
    
    fieldsets = (
        ('Customer Information', {
            'fields': ('first_name', 'last_name', 'email', 'address', 'postal_code', 'city')
        }),
        ('Order Information', {
            'fields': ('status', 'paid', 'user', 'created', 'updated', 'get_total_cost')
        }),
    )
    
    def get_total_cost(self, obj):
        return f"${obj.get_total_cost():.2f}"
    get_total_cost.short_description = 'Total Cost'