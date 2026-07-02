from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.forms import ModelForm
from  .models import Service,Booking,Address,Complaint,UserProfile,ProviderProfile,Review,AvailabilitySchedule,WorkImage

class CustomerRegistration(UserCreationForm):
    email=forms.EmailField()
    name=forms.CharField(max_length=100)
    phone=forms.CharField(max_length=15)

    class Meta:
        model=User
        fields=['username','email','password1','password2']

    def clean_email(self):
        email=self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Email already exists")
        return email
    
    def clean_phone(self):
        phone=self.cleaned_data.get('phone')
        if UserProfile.objects.filter(phone=phone).exists():
            raise forms.ValidationError("Phone Number already exists")
        return phone
    

# ✔ validates passwords
# ✔ checks username uniqueness
# ✔ hashes passwords securely
# ✔ creates a user object

class ProviderRegisterationForm(UserCreationForm):

    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control'})
    )

    class Meta:
        model = User
        fields = [
            'username',
            'email',
            'password1',
            'password2'
        ]

        widgets = {
            'username': forms.TextInput(
                attrs={'class': 'form-control'}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['password1'].widget.attrs.update({
            'class': 'form-control'
        })

        self.fields['password2'].widget.attrs.update({
            'class': 'form-control'
        })
  

class ServiceForm(forms.ModelForm):
    class Meta:
        model=Service
        fields=[
            'title','description','base_price',
            'price_type','service_area'
        ]

class BookingForm(forms.ModelForm):
    class Meta:
        model=Booking
        fields=['address','booking_date']  ###user cannot do anything in price and all.. 
        #only this fields can be edited

        widgets={
            'booking_date':forms.DateInput(
                attrs={'type':'date'}
            ),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)   # receive user from view
        super().__init__(*args, **kwargs)

        if user:
            self.fields['address'].queryset = Address.objects.filter(user=user)
        else:
            self.fields['address'].queryset = Address.objects.none()

        
class AddressForm(forms.ModelForm):
    class Meta:
        model=Address
        fields=[
            'address_line','city','state','pincode','is_default'
        ]
        widgets = {
            'address_line': forms.TextInput(attrs={'class':'form-control'}),
            'city': forms.TextInput(attrs={'class':'form-control'}),
            'state': forms.TextInput(attrs={'class':'form-control'}),
            'pincode': forms.TextInput(attrs={'class':'form-control'}),
        }
        

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'review_text']
        widgets = {
            'rating': forms.HiddenInput(),   # ⭐ hide number input
            'review_text': forms.Textarea(
                attrs={
                    'rows': 3,
                    'class': 'form-control',
                    'placeholder': 'Write your review...'
                }
            ),
        }


class ComplaintForm(forms.ModelForm):

    class Meta:
        model = Complaint
        fields = ['description']


class ProfileEditForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['name', 'phone']


class ProviderProfileForm(forms.ModelForm):

    class Meta:
        model = ProviderProfile
        fields = [
            'profession',
            'id_proof',
            'profile_photo',
            'service_description',
            'service_area'
        ]

        widgets = {
            'profession':forms.Select(attrs={'class':'form-control'}),
            'service_description': forms.Textarea(
                attrs={'class':'form-control','rows':3}
            ),
            'service_area': forms.TextInput(
                attrs={'class':'form-control'}
            ),
        }

    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)

        self.fields['id_proof'].widget.attrs.update(
            {'class':'form-control'}
        )
        self.fields['profile_photo'].widget.attrs.update(
            {'class':'form-control'}
        )


class UserEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['username', 'email']

        widgets = {
            'username': forms.TextInput(attrs={'class':'form-control'}),
            'email': forms.EmailInput(attrs={'class':'form-control'}),
        }


class AvailabilityForm(forms.ModelForm):

    class Meta:
        model = AvailabilitySchedule
        fields = ['day_of_week', 'start_time', 'end_time', 'is_available']
        widgets = {
            'day_of_week': forms.Select(attrs={'class': 'form-control'}),
            'start_time': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            'end_time': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            'is_available': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class WorkImageForm(forms.ModelForm):  
    class Meta:
        model=WorkImage
        fields=['image','description']