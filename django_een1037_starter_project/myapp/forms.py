from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm

from .models import BlogPost, Category, MenuItem


# --- Existing forms from starter project ---

class NewBlogPostForm(forms.Form):
    """Form for creating a new blog post. Validates for duplicate titles and no URLs."""
    title = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Post Title'}),
        label='Title'
    )
    content = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control'}),
        label='Content'
    )
    image = forms.FileField(
        required=False,
        widget=forms.ClearableFileInput(attrs={'class': 'form-control'}),
        label='Image'
    )

    def clean_title(self):
        title = self.cleaned_data.get('title')
        if BlogPost.objects.filter(title=title).exists():
            raise forms.ValidationError('A post with this title already exists.')
        return title

    def clean_content(self):
        content = self.cleaned_data.get('content')
        if 'http://' in content or 'https://' in content:
            raise forms.ValidationError('HTTP links are not allowed in content.')
        return content


class EditBlogPostForm(forms.Form):
    """Form for editing an existing blog post's content and image."""
    content = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control'}),
        label='Content'
    )
    image = forms.FileField(
        required=False,
        widget=forms.ClearableFileInput(attrs={'class': 'form-control'}),
        label='Image'
    )

    def clean_content(self):
        content = self.cleaned_data.get('content')
        if 'http://' in content or 'https://' in content:
            raise forms.ValidationError('HTTP links are not allowed in content.')
        return content


# --- New forms for the coffee shop CRUD operations ---

class CategoryForm(forms.ModelForm):
    """Form for creating/editing a menu category (staff only)."""
    class Meta:
        model = Category
        fields = ['name', 'description']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def clean_name(self):
        name = self.cleaned_data.get('name')
        if not name or len(name.strip()) < 2:
            raise forms.ValidationError('Category name must be at least 2 characters.')
        return name.strip()


class MenuItemForm(forms.ModelForm):
    """Form for creating or editing a menu item (staff only).
    Validates that the price is a positive number."""
    class Meta:
        model = MenuItem
        fields = ['category', 'name', 'description', 'price', 'available']
        widgets = {
            'category': forms.Select(attrs={'class': 'form-select'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'min': '0.01', 'step': '0.01'}),
            'available': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def clean_price(self):
        # Server-side validation: price must be a positive value
        price = self.cleaned_data.get('price')
        if price is None or price <= 0:
            raise forms.ValidationError('Price must be greater than £0.00.')
        return price

    def clean_name(self):
        name = self.cleaned_data.get('name')
        if not name or len(name.strip()) < 2:
            raise forms.ValidationError('Item name must be at least 2 characters.')
        return name.strip()


class OrderNotesForm(forms.Form):
    """Simple form for special order notes/instructions when placing an order."""
    notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3,
                                      'placeholder': 'Any special instructions? (e.g. extra sugar, oat milk)'}),
        label='Special Instructions',
        max_length=500,
    )


class OrderStatusForm(forms.Form):
    """Form for staff to update the status of an existing order.
    This demonstrates an UPDATE operation on the Order model."""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('ready', 'Ready for Pickup'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    status = forms.ChoiceField(
        choices=STATUS_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Order Status'
    )

    def clean_status(self):
        status = self.cleaned_data.get('status')
        valid = [c[0] for c in self.STATUS_CHOICES]
        if status not in valid:
            raise forms.ValidationError('Invalid status selected.')
        return status


# --- User authentication forms ---

class RegistrationForm(UserCreationForm):
    """User registration form extending Django's built-in UserCreationForm.
    Adds email, phone, and address fields for the UserProfile."""
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control'})
    )
    phone = forms.CharField(
        max_length=20,
        required=False,
        label='Phone Number',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 07700 900000'})
    )
    address = forms.CharField(
        required=False,
        label='Address',
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3})
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Add Bootstrap classes to password fields from parent form
        self.fields['password1'].widget.attrs['class'] = 'form-control'
        self.fields['password2'].widget.attrs['class'] = 'form-control'

    def clean_email(self):
        # Server-side validation: no duplicate email addresses allowed
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('An account with this email address already exists.')
        return email

    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if phone:
            # Strip spaces for storage, allow digits and +
            cleaned = ''.join(c for c in phone if c.isdigit() or c in '+- ()')
            if len(cleaned) < 7:
                raise forms.ValidationError('Please enter a valid phone number.')
        return phone


class LoginForm(forms.Form):
    """Simple login form with username and password."""
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password'})
    )

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if not username or len(username.strip()) == 0:
            raise forms.ValidationError('Username is required.')
        return username.strip()
