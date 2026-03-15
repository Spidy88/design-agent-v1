/**
 * Blog interactivity: expandable sections, chapter navigation,
 * conversation loading, and preview iframes.
 */

// Expandable sections
document.addEventListener('click', (e) => {
  const toggle = e.target.closest('.expandable-toggle');
  if (!toggle) return;

  toggle.classList.toggle('open');
  const content = toggle.nextElementSibling;
  if (content) content.classList.toggle('open');
});

// Sticky chapter nav active state
const chapterNav = document.querySelector('.chapter-nav');
if (chapterNav) {
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const id = entry.target.id;
        chapterNav.querySelectorAll('a').forEach(a => {
          a.classList.toggle('active', a.getAttribute('href') === `#${id}`);
        });
      }
    });
  }, { rootMargin: '-80px 0px -70% 0px' });

  document.querySelectorAll('.chapter[id]').forEach(ch => observer.observe(ch));
}

// Load and render conversation for a chapter
async function loadConversation(chapterId, containerId) {
  const container = document.getElementById(containerId);
  if (!container || container.dataset.loaded) return;

  try {
    const resp = await fetch('transcript/parsed.json');
    const data = await resp.json();

    const messages = data.messages.filter(m => m.phase === chapterId);
    if (!messages.length) {
      container.innerHTML = '<p style="color:var(--gray-400);font-style:italic;">No messages in this phase.</p>';
      container.dataset.loaded = 'true';
      return;
    }

    container.innerHTML = messages.map(m => {
      const isUser = m.type === 'user';
      const roleClass = isUser ? 'msg-user' : 'msg-assistant';
      const avatar = isUser ? 'NF' : 'AI';
      const role = isUser ? 'Nick' : 'Claude';
      const decisionClass = m.is_decision_point ? ' decision-point' : '';

      // Convert content to paragraphs
      const paragraphs = m.content
        .split('\n\n')
        .filter(p => p.trim())
        .slice(0, 6) // Cap at 6 paragraphs for readability
        .map(p => `<p>${escapeHtml(p.trim())}</p>`)
        .join('');

      const toolTags = (m.tools_used || [])
        .map(t => `<span class="msg-tool-tag">${t}</span>`)
        .join('');

      const ts = m.timestamp ? formatTimestamp(m.timestamp) : '';

      return `
        <div class="msg ${roleClass}${decisionClass}">
          <div class="msg-avatar">${avatar}</div>
          <div class="msg-body">
            <div class="msg-role">${role}</div>
            <div class="msg-content">${paragraphs}</div>
            ${toolTags ? `<div class="msg-tools">${toolTags}</div>` : ''}
            ${ts ? `<div class="msg-timestamp">${ts}</div>` : ''}
          </div>
        </div>
      `;
    }).join('');

    container.dataset.loaded = 'true';
  } catch (err) {
    container.innerHTML = `<p style="color:var(--gray-400);">Could not load conversation: ${err.message}</p>`;
  }
}

function escapeHtml(text) {
  const div = document.createElement('div');
  div.textContent = text;
  return div.innerHTML;
}

function formatTimestamp(ts) {
  try {
    const d = new Date(ts);
    return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric' }) +
      ' · ' +
      d.toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit' });
  } catch {
    return '';
  }
}

// Load JSON artifact into a viewer
async function loadArtifact(path, containerId) {
  const container = document.getElementById(containerId);
  if (!container || container.dataset.loaded) return;

  try {
    const resp = await fetch(path);
    const data = await resp.json();
    const formatted = JSON.stringify(data, null, 2);

    // Basic syntax highlighting
    const highlighted = formatted
      .replace(/"([^"]+)":/g, '<span class="json-key">"$1"</span>:')
      .replace(/: "([^"]*)"([,\n])/g, ': <span class="json-string">"$1"</span>$2')
      .replace(/: (\d+\.?\d*)([,\n])/g, ': <span class="json-number">$1</span>$2');

    container.innerHTML = highlighted;
    container.dataset.loaded = 'true';
  } catch (err) {
    container.textContent = `Could not load: ${err.message}`;
  }
}

// Auto-resize iframes
document.querySelectorAll('.preview-container iframe').forEach(iframe => {
  iframe.addEventListener('load', () => {
    try {
      const height = iframe.contentDocument.documentElement.scrollHeight;
      iframe.style.height = Math.min(height, 800) + 'px';
    } catch {
      iframe.style.height = '600px';
    }
  });
});
