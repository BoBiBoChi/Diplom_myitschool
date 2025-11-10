from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm, PasswordChangeForm
from django.contrib.auth import login, update_session_auth_hash
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.urls import reverse

from game_catalog.models import Game
from news.models import News

from .models import UserProfile, Collection, CollectionItem
from django.contrib.auth.models import User
from django.db import IntegrityError

def auth_page(request):
    active_tab = request.GET.get('tab', 'login')
    register_form = UserCreationForm()
    login_form = AuthenticationForm()

    if request.method == 'POST':
        if 'register' in request.POST:
            register_form = UserCreationForm(request.POST)
            if register_form.is_valid():
                user = register_form.save()
                login(request, user)
                messages.success(request, f"Добро пожаловать, {user.username}!")
                return redirect('profile')
            else:
                active_tab = 'register'

        elif 'login' in request.POST:
            login_form = AuthenticationForm(data=request.POST)
            if login_form.is_valid():
                user = login_form.get_user()
                login(request, user)
                messages.success(request, f"Вы вошли как {user.username}!")
                return redirect('profile')
            else:
                active_tab = 'login'

    return render(request, 'accounts/auth_page.html', {
        'register_form': register_form,
        'login_form': login_form,
        'active_tab': active_tab,
    })

def _collection_get_title(col):
    if hasattr(col, 'title') and getattr(col, 'title'):
        return col.title
    if hasattr(col, 'name') and getattr(col, 'name'):
        try:
            col.title = col.name
        except Exception:
            pass
        return col.name
    try:
        col.title = f"Подборка #{col.id}"
    except Exception:
        pass
    return getattr(col, 'title', f"Подборка #{getattr(col, 'id', '?')}")

def _safe_attr(obj, *attrs, default=None):
    cur = obj
    for a in attrs:
        if cur is None:
            return default
        if not hasattr(cur, a):
            return default
        cur = getattr(cur, a)
    return cur if cur is not None else default

@login_required
def profile(request):
    UserProfile.objects.get_or_create(user=request.user)
    collections_qs = Collection.objects.filter(user=request.user).order_by('-created_at')
    collections = []
    for c in collections_qs:
        _collection_get_title(c)
        collections.append(c)

    selected_collection = None
    collection_items = None
    selected_id = request.GET.get('collection_id') or request.GET.get('active')

    if selected_id:
        try:
            selected_collection = get_object_or_404(Collection, id=int(selected_id), user=request.user)
            _collection_get_title(selected_collection)
            items_qs = CollectionItem.objects.filter(collection=selected_collection).select_related('game', 'news')
            collection_items = []
            for ci in items_qs:
                entry = {'ci_id': ci.id, 'game': None, 'news': None}
                if ci.item_type == 'game' and getattr(ci, 'game', None):
                    entry['game'] = ci.game
                elif ci.item_type == 'news' and getattr(ci, 'news', None):
                    entry['news'] = ci.news
                else:
                    continue
                collection_items.append(entry)
        except Exception:
            selected_collection = None
            collection_items = None

    return render(request, 'accounts/profile.html', {
        'collections': collections,
        'selected_collection': selected_collection,
        'collection_items': collection_items,
    })

@login_required
def profile_edit(request):
    if request.method == 'POST':
        if 'change_username' in request.POST:
            new_username = request.POST.get('username', '').strip()
            if new_username:
                if User.objects.exclude(pk=request.user.pk).filter(username=new_username).exists():
                    messages.error(request, "Имя пользователя уже занято.")
                else:
                    request.user.username = new_username
                    request.user.save()
                    messages.success(request, "Имя пользователя успешно изменено.")
            return redirect('profile_edit')

        elif 'change_password' in request.POST:
            form = PasswordChangeForm(user=request.user, data=request.POST)
            if form.is_valid():
                user = form.save()
                update_session_auth_hash(request, user)
                messages.success(request, "Пароль успешно изменён.")
                return redirect('profile_edit')
            else:
                for _, errs in form.errors.items():
                    for e in errs:
                        messages.error(request, e)
                return redirect('profile_edit')
    else:
        form = PasswordChangeForm(user=request.user)

    return render(request, 'accounts/profile_edit.html', {
        'password_form': form,
    })

@login_required
def create_collection(request):
    if request.method == 'POST':
        title = request.POST.get('title') or request.POST.get('name') or ''
        title = title.strip()
        if title:
            created = False
            try:
                Collection.objects.create(user=request.user, title=title)
                created = True
            except Exception:
                try:
                    Collection.objects.create(user=request.user, name=title)
                    created = True
                except Exception:
                    created = False
            if created:
                messages.success(request, f"Подборка «{title}» создана.")
            else:
                messages.error(request, "Не удалось создать подборку (проверьте модель).")
    return redirect('profile')

@login_required
def add_to_collection(request, item_type, pk):
    if request.method != 'POST':
        return redirect(request.META.get('HTTP_REFERER', '/'))

    obj = None
    if item_type == 'game':
        obj = get_object_or_404(Game, pk=pk)
    elif item_type == 'news':
        obj = get_object_or_404(News, pk=pk)
    else:
        messages.error(request, 'Ошибка: неизвестный тип объекта.')
        return redirect(request.META.get('HTTP_REFERER', '/'))

    collection_id = request.POST.get('collection_id')
    if collection_id == 'new':
        new_title = request.POST.get('new_collection_title') or request.POST.get('new_collection_name') or ''
        new_title = new_title.strip()
        if not new_title:
            messages.error(request, 'Введите название новой подборки.')
            return redirect(request.META.get('HTTP_REFERER', '/'))
        try:
            collection = Collection.objects.create(user=request.user, title=new_title)
        except Exception:
            try:
                collection = Collection.objects.create(user=request.user, name=new_title)
            except Exception:
                messages.error(request, 'Не удалось создать новую подборку.')
                return redirect(request.META.get('HTTP_REFERER', '/'))
    else:
        collection = get_object_or_404(Collection, id=collection_id, user=request.user)

    ci = CollectionItem(collection=collection, item_type=item_type)
    if item_type == 'game':
        ci.game = obj
    else:
        ci.news = obj

    try:
        ci.save()
        messages.success(request, f"«{getattr(obj, 'title', str(obj))}» добавлен(а) в подборку «{_collection_get_title(collection)}»")
    except IntegrityError:
        messages.info(request, f"«{getattr(obj, 'title', str(obj))}» уже в подборке «{_collection_get_title(collection)}»")
    except Exception:
        messages.error(request, "Не удалось добавить элемент в подборку.")

    return redirect(request.META.get('HTTP_REFERER', '/'))

@login_required
def remove_from_collection(request, *args, **kwargs):
    if request.method != 'POST':
        return redirect('profile')

    item_id = None
    collection_obj = None

    if 'item_id' in kwargs:
        item_id = kwargs.get('item_id')
    if 'collection_id' in kwargs:
        try:
            collection_obj = get_object_or_404(Collection, id=int(kwargs.get('collection_id')), user=request.user)
        except Exception:
            collection_obj = None

    if item_id is None and args:
        if len(args) == 1:
            item_id = args[0]
        elif len(args) >= 2:
            try:
                possible_collection_id = int(args[0])
                item_id = int(args[1])
                try:
                    collection_obj = get_object_or_404(Collection, id=possible_collection_id, user=request.user)
                except Exception:
                    collection_obj = None
            except Exception:
                try:
                    item_id = int(args[1])
                except Exception:
                    item_id = None

    if not item_id:
        messages.error(request, "Не указан элемент для удаления.")
        return redirect('profile')

    try:
        if collection_obj:
            ci = get_object_or_404(CollectionItem, id=int(item_id), collection=collection_obj)
        else:
            ci = get_object_or_404(CollectionItem, id=int(item_id), collection__user=request.user)
    except Exception:
        messages.error(request, "Элемент не найден.")
        return redirect('profile')

    obj = getattr(ci, 'game', None) or getattr(ci, 'news', None)
    item_title = getattr(obj, 'title', str(obj))
    coll = ci.collection
    ci.delete()
    messages.success(request, f"«{item_title}» удалён(а) из подборки «{_collection_get_title(coll)}»")

    try:
        return redirect(f"{reverse('profile')}?collection_id={coll.id}")
    except Exception:
        return redirect('profile')

@login_required
def delete_collection(request, collection_id):
    if request.method == 'POST':
        collection = get_object_or_404(Collection, id=collection_id, user=request.user)
        title = _collection_get_title(collection)
        collection.delete()
        messages.success(request, f"Подборка «{title}» удалена.")
    return redirect('profile')






