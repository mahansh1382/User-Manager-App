from django.contrib.auth .forms import UserCreationForm
from django.views import generic
from django.urls import reverse_lazy 
from.forms import CustomUser
from django .shortcuts import render ,redirect

class sign_in(generic.CreateView):
    template_name='registration/signin.html'
    form_class=CustomUser
    success_url=reverse_lazy('login')

def user_name_change(request):
    if request.method=='POST':
        new_user = request.POST.get('username')
        
        if new_user :
            request.user.username=new_user
            request.user.save()
            return redirect('main_page')
        
    return render(request,'registration/username_change.html')