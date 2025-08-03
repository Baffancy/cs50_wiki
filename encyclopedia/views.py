from django.shortcuts import render,redirect
import markdown
from . import util
import random


def index(request):
    return render(request, "encyclopedia/index.html", {
        "entries": util.list_entries()
    })


def entry(request, title):

    content = util.get_entry(title)

    if content:
        html_content = markdown.markdown(content)
        return render(request, "encyclopedia/entry.html", 
                      {
                          "title" : title,
                          "content" : html_content
                      })
    else:
        return render(request, "encyclopedia/error.html", {
            "message": "The requested page was not found."
        })



def search(request):
    query = request.GET.get("q", "").strip()

    if not query:
        return redirect("index")

    entries = util.list_entries()

    # Exact match (case-insensitive)
    for entry in entries:
        if entry.lower() == query.lower():
            return redirect("entry", title=entry)

    # Partial matches
    results = [entry for entry in entries if query.lower() in entry.lower()]

    return render(request, "encyclopedia/search.html", {
        "query": query,
        "results": results
    })

def new(request):
    if request.method == "POST":
        title = request.POST.get("title").strip()
        content = request.POST.get("content").strip()

        # Check if entry already exists (case-insensitive)
        existing_entries = util.list_entries()
        for entry in existing_entries:
            if entry.lower() == title.lower():
                return render(request, "encyclopedia/new.html", {
                    "error": "An entry with this title already exists."
                })

        # Save and redirect to the new page
        util.save_entry(title, content)
        return redirect("entry", title=title)

    # If GET request, just show the form
    return render(request, "encyclopedia/new.html")

def edit(request, title):
    if request.method == "POST":
        # Save the edited content
        content = request.POST.get("content").strip()
        util.save_entry(title, content)
        return redirect("entry", title=title)

    # For GET request, show the edit form with existing content
    content = util.get_entry(title)
    if content is None:
        return render(request, "encyclopedia/error.html", {
            "message": "The page you're trying to edit does not exist."
        })

    return render(request, "encyclopedia/edit.html", {
        "title": title,
        "content": content
    })


def random_page(request):
    entries = util.list_entries()
    if not entries:
        return render(request, "encyclopedia/error.html", {
            "message": "No entries available."
        })
    
    random_title = random.choice(entries)
    return redirect("entry", title=random_title)