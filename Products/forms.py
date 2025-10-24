from django import forms
from .models import Product, ProductImage, MobileDetail, LaptopDetail, HeadphoneDetail, AccessoryDetail, Review
from ckeditor_uploader.widgets import CKEditorUploadingWidget

class ProductForm(forms.ModelForm):
    long_description = forms.CharField(
        widget=CKEditorUploadingWidget(config_name='custom_toolbar'),
        required=False,
    )

    class Meta:
        model = Product
        fields = [
            'category', 'brand', 'name', 'short_description',
            'long_description', 'price', 'stock', 'is_available'
        ]
        widgets = {
            'short_description': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super(ProductForm, self).__init__(*args, **kwargs)
        for field_name in self.fields:
            if field_name == 'is_available':
                self.fields[field_name].widget.attrs.update({'class': 'form-check-input'})
            else:
                self.fields[field_name].widget.attrs.update({'class': 'form-control'})




class ProductImageForm(forms.ModelForm):
    class Meta:
        model = ProductImage
        fields = ['image', 'alt_text']
    def __init__(self, *args, **kwargs):
        super(ProductImageForm, self).__init__(*args, **kwargs)
        for field_name in self.fields:
            self.fields[field_name].widget.attrs['class'] = 'form-control'


class MobileDetailForm(forms.ModelForm):
    class Meta:
        model = MobileDetail
        fields = ['ram', 'storage', 'battery', 'display_size', 'os', 'camera']
    def __init__(self, *args, **kwargs):
        super(MobileDetailForm, self).__init__(*args, **kwargs)
        for field_name in self.fields:
            self.fields[field_name].widget.attrs['class'] = 'form-control'


class LaptopDetailForm(forms.ModelForm):
    class Meta:
        model = LaptopDetail
        fields = ['processor', 'ram', 'storage', 'display_size', 'graphics_card', 'os']
    def __init__(self, *args, **kwargs):
        super(LaptopDetailForm, self).__init__(*args, **kwargs)
        for field_name in self.fields:
            self.fields[field_name].widget.attrs['class'] = 'form-control'

class HeadphoneDetailForm(forms.ModelForm):
    class Meta:
        model = HeadphoneDetail
        fields = ['type', 'battery_life', 'noise_cancellation', 'microphone']
    def __init__(self, *args, **kwargs):
        super(HeadphoneDetailForm, self).__init__(*args, **kwargs)
        for field_name in self.fields:
            self.fields[field_name].widget.attrs['class'] = 'form-control'

class AccessoryDetailForm(forms.ModelForm):
    class Meta:
        model = AccessoryDetail
        fields = [
            'accessory_type', 'compatibility', 'connectivity',
            'color', 'size', 'warranty'
        ]
    def __init__(self, *args, **kwargs):
        super(AccessoryDetailForm, self).__init__(*args, **kwargs)
        for field_name in self.fields:
            self.fields[field_name].widget.attrs['class'] = 'form-control'

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'comment']
    def __init__(self, *args, **kwargs):
        super(ReviewForm, self).__init__(*args, **kwargs)
        for field_name in self.fields:
            self.fields[field_name].widget.attrs['class'] = 'form-control'


RATING_CHOICES = [(i, '★' * i) for i in range(1, 6)]

class ReviewForm(forms.ModelForm):
    rating = forms.ChoiceField(choices=RATING_CHOICES, widget=forms.RadioSelect)

    class Meta:
        model = Review
        fields = ['rating', 'comment']
        widgets = {
            'comment': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Write your review here...',
                'rows': 3
            }),
        }
