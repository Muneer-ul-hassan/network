function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

function editPost(postId) {
    const content = document.querySelector(`#post-content-${postId}`);
    const initialContent = content.innerHTML;
    content.innerHTML = `<textarea class="form-control">${initialContent}</textarea><button class="btn btn-sm btn-primary mt-2">Save</button>`;
    content.querySelector('button').addEventListener('click', () => {
        const newContent = content.querySelector('textarea').value;
        fetch(`/edit/${postId}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken')
            },
            body: JSON.stringify({
                content: newContent
            })
        })
        .then(response => response.json())
        .then(result => {
            console.log(result);
            content.innerHTML = newContent;
        });
    });
}

function likePost(postId) {
    fetch(`/like/${postId}`, {
        method: 'PUT',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken')
        }
    })
    .then(response => response.json())
    .then(result => {
        const likeCount = document.querySelector(`#like-count-${postId}`);
        const likeButton = document.querySelector(`#like-button-${postId}`);
        likeCount.innerHTML = result.likes;
        likeButton.innerHTML = result.liked ? "Unlike" : "Like";
    });
}

function followUser(username) {
    fetch(`/follow/${username}`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken')
        }
    })
    .then(response => response.json())
    .then(result => {
        console.log(result);
        const followButton = document.querySelector(`#follow-button`);
        const followersCount = document.querySelector(`#followers-count`);
        followButton.innerHTML = result.is_following ? "Unfollow" : "Follow";
        followersCount.innerHTML = result.followers_count;
    });
}