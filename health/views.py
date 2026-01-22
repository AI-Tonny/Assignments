from django.http import HttpResponse

def health(request):
    return HttpResponse("Service is health", status=200)