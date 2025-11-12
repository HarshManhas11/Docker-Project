// Fetch all posts from backend
function loadPosts() {
  fetch("http://localhost:5000/posts")
    .then(response => response.json())
    .then(posts => {
      const container = document.getElementById("posts");
      container.innerHTML = ""; // Clear existing posts
      posts.forEach(p => {
        const div = document.createElement("div");
        div.className = "post";
        div.innerHTML = `<h3>${p.title}</h3><p>${p.content}</p>`;
        container.appendChild(div);
      });
    })
    .catch(err => console.error("Error fetching posts:", err));
}

// Submit new post
document.getElementById("postForm").addEventListener("submit", async (e) => {
  e.preventDefault();

  const title = document.getElementById("title").value;
  const content = document.getElementById("content").value;

  const response = await fetch("http://localhost:5000/add", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ title, content })
  });

  const result = await response.json();
  console.log(result);

  // Reload posts after adding
  loadPosts();

  // Clear form
  document.getElementById("title").value = "";
  document.getElementById("content").value = "";
});

// Initial load
loadPosts();
