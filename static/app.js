(function () {
    const chatArea = document.getElementById("chat-area");
    const chatForm = document.getElementById("chat-form");
    const queryInput = document.getElementById("query-input");
    const sendBtn = document.getElementById("send-btn");
    const roleSelect = document.getElementById("role-select");

    let isLoading = false;

    chatForm.addEventListener("submit", function (e) {
        e.preventDefault();
        sendMessage();
    });

    queryInput.addEventListener("keydown", function (e) {
        if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });

    queryInput.addEventListener("input", function () {
        this.style.height = "auto";
        this.style.height = Math.min(this.scrollHeight, 120) + "px";
    });

    function sendMessage() {
        const query = queryInput.value.trim();
        if (!query || isLoading) return;

        const role = roleSelect.value;
        renderUserMessage(query);
        queryInput.value = "";
        queryInput.style.height = "auto";

        setLoading(true);

        fetch("/api/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ query: query, role: role }),
        })
            .then(function (res) {
                if (!res.ok) {
                    return res.json().then(function (data) {
                        throw new Error(data.detail || "Request failed (" + res.status + ")");
                    });
                }
                return res.json();
            })
            .then(function (data) {
                renderAssistantMessage(data);
            })
            .catch(function (err) {
                renderError(err.message || "Something went wrong.");
            })
            .finally(function () {
                setLoading(false);
            });
    }

    function setLoading(loading) {
        isLoading = loading;
        sendBtn.disabled = loading;
        if (loading) {
            var el = document.createElement("div");
            el.className = "loading";
            el.id = "loading-indicator";
            el.innerHTML = '<div class="dots"><span></span><span></span><span></span></div>';
            chatArea.appendChild(el);
            scrollToBottom();
        } else {
            var indicator = document.getElementById("loading-indicator");
            if (indicator) indicator.remove();
        }
    }

    function renderUserMessage(text) {
        var el = document.createElement("div");
        el.className = "message user";
        el.textContent = text;
        chatArea.appendChild(el);
        scrollToBottom();
    }

    function renderAssistantMessage(data) {
        var wrapper = document.createElement("div");
        wrapper.className = "message assistant";

        var answerEl = document.createElement("div");
        answerEl.className = "answer-text";
        answerEl.textContent = data.answer;
        wrapper.appendChild(answerEl);

        if (data.citations && data.citations.length > 0) {
            wrapper.appendChild(renderCitations(data.citations));
        }

        if (data.tools_used && data.tools_used.length > 0) {
            wrapper.appendChild(renderToolUsage(data.tools_used));
        }

        if (data.latency_ms) {
            var badge = document.createElement("span");
            badge.className = "latency-badge";
            badge.textContent = data.latency_ms + "ms";
            wrapper.appendChild(badge);
        }

        chatArea.appendChild(wrapper);
        scrollToBottom();
    }

    function renderCitations(citations) {
        var block = document.createElement("div");
        block.className = "citations-block";

        var heading = document.createElement("h4");
        heading.textContent = "Sources";
        block.appendChild(heading);

        citations.forEach(function (c) {
            var item = document.createElement("div");
            item.className = "citation-item";

            var docId = document.createElement("span");
            docId.className = "doc-id";
            docId.textContent = c.doc_id;
            item.appendChild(docId);

            item.appendChild(document.createTextNode(" \u2014 " + c.title + " \u203A " + c.section));

            if (c.excerpt) {
                var excerpt = document.createElement("span");
                excerpt.className = "excerpt";
                excerpt.textContent = '"' + c.excerpt.substring(0, 150) + (c.excerpt.length > 150 ? '...' : '') + '"';
                item.appendChild(excerpt);
            }

            block.appendChild(item);
        });

        return block;
    }

    function renderToolUsage(toolsUsed) {
        var details = document.createElement("details");
        details.className = "tool-usage";

        var summary = document.createElement("summary");
        summary.textContent = "Tools Used (" + toolsUsed.length + ")";
        details.appendChild(summary);

        toolsUsed.forEach(function (t) {
            var item = document.createElement("div");
            item.className = "tool-item";
            var params = JSON.stringify(t.params || {});
            var fields = (t.fields_used && t.fields_used.length > 0) ? " \u2192 fields: " + t.fields_used.join(", ") : "";
            item.textContent = t.tool + "(" + params + ")" + fields;
            details.appendChild(item);
        });

        return details;
    }

    function renderError(message) {
        var el = document.createElement("div");
        el.className = "message error";
        el.textContent = "\u26A0 " + message;
        chatArea.appendChild(el);
        scrollToBottom();
    }

    function scrollToBottom() {
        chatArea.scrollTop = chatArea.scrollHeight;
    }
})();
