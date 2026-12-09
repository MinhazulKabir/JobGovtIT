from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.core.paginator import Paginator
from django.db.models import BooleanField, Count, Exists, IntegerField, OuterRef, Q, Subquery, Value
from django.http import HttpResponseNotAllowed
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import SignUpForm
from .models import Bookmark, Category, Question, QuestionAttempt, QuestionGroup, WrittenCollection, WrittenResource


def _question_queryset(user):
    questions = Question.objects.filter(is_active=True).select_related("category").prefetch_related("choices")
    if not user.is_authenticated:
        return questions.annotate(
            has_wrong=Value(False, output_field=BooleanField()),
            latest_choice=Value(None, output_field=IntegerField()),
            latest_correct=Value(None, output_field=BooleanField()),
            is_bookmarked=Value(False, output_field=BooleanField()),
        )

    user_attempts = QuestionAttempt.objects.filter(user=user, question=OuterRef("pk"))
    latest_attempt = user_attempts.order_by("-attempted_at", "-pk")
    return questions.annotate(
        has_wrong=Exists(user_attempts.filter(is_correct=False).order_by()),
        latest_choice=Subquery(latest_attempt.values("selected_index")[:1]),
        latest_correct=Subquery(latest_attempt.values("is_correct")[:1]),
        is_bookmarked=Exists(Bookmark.objects.filter(user=user, question=OuterRef("pk"))),
    )


def _category_list():
    return Category.objects.annotate(
        active_question_count=Count("questions", filter=Q(questions__is_active=True))
    )


def home(request):
    categories = _category_list()
    groups = QuestionGroup.objects.annotate(
        question_count=Count("questions", filter=Q(questions__is_active=True))
    )
    written_collections = WrittenCollection.objects.annotate(resource_count=Count("resources"))
    context = {
        "categories": categories,
        "groups": groups,
        "written_collections": written_collections,
        "question_count": Question.objects.filter(is_active=True).count(),
        "category_count": categories.count(),
    }
    if request.user.is_authenticated:
        attempts = QuestionAttempt.objects.filter(user=request.user)
        context.update(
            {
                "attempt_count": attempts.count(),
                "correct_count": attempts.filter(is_correct=True).count(),
                "wrong_count": attempts.filter(is_correct=False).values("question_id").distinct().count(),
                "bookmark_count": Bookmark.objects.filter(user=request.user).count(),
            }
        )
    return render(request, "bank/home.html", context)


def mcq_home(request):
    groups = QuestionGroup.objects.annotate(
        question_count=Count("questions", filter=Q(questions__is_active=True))
    )
    return render(
        request,
        "bank/mcq_home.html",
        {
            "topic_groups": groups.filter(group_type=QuestionGroup.GroupType.TOPIC),
            "exam_groups": groups.filter(group_type=QuestionGroup.GroupType.EXAM),
        },
    )


def question_list(request, group_slug=""):
    state = request.GET.get("state", "all")
    if state not in {"all", "wrong", "favorites"}:
        state = "all"
    if state in {"wrong", "favorites"} and not request.user.is_authenticated:
        return redirect(f"{reverse('login')}?{urlencode({'next': request.get_full_path()})}")

    questions = _question_queryset(request.user)
    group = None
    if group_slug:
        group = QuestionGroup.objects.filter(slug=group_slug).first()
        if group is None:
            return page_not_found(request)
        questions = questions.filter(groups=group)
    category_slug = request.GET.get("category", "").strip()
    source_label = request.GET.get("source", "").strip()
    search = request.GET.get("q", "").strip()
    if category_slug:
        questions = questions.filter(category__slug=category_slug)
    if source_label:
        questions = questions.filter(source_label=source_label)
    if search:
        questions = questions.filter(
            Q(prompt__icontains=search)
            | Q(choices__text__icontains=search)
            | Q(category__name__icontains=search)
            | Q(category__name_bn__icontains=search)
            | Q(source_label__icontains=search)
        ).distinct()
    if state == "wrong":
        questions = questions.filter(has_wrong=True)
    elif state == "favorites":
        questions = questions.filter(is_bookmarked=True)

    questions = questions.order_by("category__sort_order", "pk")
    paginator = Paginator(questions, 20)
    page_obj = paginator.get_page(request.GET.get("page"))
    page_query = request.GET.copy()
    page_query.pop("page", None)
    answered_raw = request.GET.get("answered", "")
    answered_id = int(answered_raw) if answered_raw.isdigit() else None

    return render(
        request,
        "bank/questions.html",
        {
            "page_obj": page_obj,
            "categories": _category_list(),
            "selected_category": category_slug,
            "selected_source": source_label,
            "search": search,
            "state": state,
            "answered_id": answered_id,
            "page_query": page_query.urlencode(),
            "group": group,
        },
    )


def written_home(request):
    collections = WrittenCollection.objects.annotate(resource_count=Count("resources"))
    return render(request, "bank/written_home.html", {"collections": collections})


def written_collection(request, slug):
    collection = WrittenCollection.objects.filter(slug=slug).first()
    if collection is None:
        return page_not_found(request)
    resources = collection.resources.all()
    search = request.GET.get("q", "").strip()
    if search:
        resources = resources.filter(Q(title__icontains=search) | Q(title_bn__icontains=search))
    page_obj = Paginator(resources, 24).get_page(request.GET.get("page"))
    page_query = request.GET.copy()
    page_query.pop("page", None)
    return render(
        request,
        "bank/written_collection.html",
        {"collection": collection, "page_obj": page_obj, "search": search, "page_query": page_query.urlencode()},
    )


def written_resource(request, collection_slug, slug):
    resource = WrittenResource.objects.select_related("collection").filter(
        slug=slug,
        collection__slug=collection_slug,
    ).first()
    if resource is None:
        return page_not_found(request)
    return render(request, "bank/written_resource.html", {"resource": resource})


def _safe_next(request, fallback):
    candidate = request.POST.get("next", "")
    if url_has_allowed_host_and_scheme(
        candidate,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return candidate
    return fallback


def _with_answered(url, question_id):
    parts = urlsplit(url)
    query = [(key, value) for key, value in parse_qsl(parts.query) if key != "answered"]
    query.append(("answered", str(question_id)))
    return urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(query), f"question-{question_id}"))


@login_required
@require_POST
def submit_answer(request, question_id):
    question = get_object_or_404(Question, pk=question_id, is_active=True)
    raw_choice = request.POST.get("choice_index", "")
    if not raw_choice.isdigit():
        messages.error(request, "একটি অপশন বেছে নিন।")
        return redirect(_safe_next(request, reverse("questions")))
    choice_index = int(raw_choice)
    if not question.choices.filter(position=choice_index).exists():
        messages.error(request, "এই অপশনটি পাওয়া যায়নি।")
        return redirect(_safe_next(request, reverse("questions")))

    is_correct = choice_index == question.correct_index
    QuestionAttempt.objects.create(
        user=request.user,
        question=question,
        selected_index=choice_index,
        is_correct=is_correct,
    )
    messages.success(request, "সঠিক উত্তর!" if is_correct else "উত্তরটি ভুল। সঠিক উত্তরটি দেখুন।")
    next_url = _safe_next(request, reverse("questions"))
    return redirect(_with_answered(next_url, question.pk))


@login_required
@require_POST
def toggle_bookmark(request, question_id):
    question = get_object_or_404(Question, pk=question_id, is_active=True)
    bookmark, created = Bookmark.objects.get_or_create(user=request.user, question=question)
    if created:
        messages.success(request, "প্রশ্নটি পছন্দের তালিকায় রাখা হয়েছে।")
    else:
        bookmark.delete()
        messages.info(request, "প্রশ্নটি পছন্দের তালিকা থেকে সরানো হয়েছে।")
    return redirect(_safe_next(request, reverse("questions")))


def register(request):
    if request.user.is_authenticated:
        return redirect("home")
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "আপনার অ্যাকাউন্ট তৈরি হয়েছে।")
        return redirect("home")
    return render(request, "bank/register.html", {"form": form})


@require_POST
def logout_view(request):
    logout(request)
    messages.info(request, "আপনি সাইন আউট করেছেন।")
    return redirect("home")


def page_not_found(request, exception=None, **kwargs):
    return render(request, "404.html", status=404)


def server_error(request):
    return render(request, "500.html", status=500)
