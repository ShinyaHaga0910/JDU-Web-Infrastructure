const messages = {
  ja: ['コピー', 'コピーしました', '枠内の文字を選択してコピーしてください'],
  ru: ['Копировать', 'Скопировано', 'Выделите и скопируйте текст из блока'],
  uz: ['Nusxalash', 'Nusxalandi', 'Ramkadagi matnni belgilab, nusxalang'],
};

const [copyLabel, copied, failed] = messages[document.documentElement.lang];

for (const value of document.querySelectorAll('pre > code.language-copy-value')) {
  // Markdown renderers emit a final newline for fenced blocks.
  const text = value.textContent.replace(/\r?\n$/, '');
  value.textContent = text;
  const block = value.parentElement;
  const wrapper = document.createElement('div');
  wrapper.className = 'copy-value';

  const controls = document.createElement('div');
  controls.className = 'copy-value-controls';
  const button = document.createElement('button');
  button.type = 'button';
  button.textContent = copyLabel;
  button.setAttribute('aria-label', copyLabel + ' ' + text);
  const status = document.createElement('span');
  status.setAttribute('role', 'status');
  let confirmationTimer;
  button.addEventListener('click', async () => {
    clearTimeout(confirmationTimer);
    status.textContent = '';
    try {
      await navigator.clipboard.writeText(text);
      status.textContent = copied;
      confirmationTimer = setTimeout(() => { status.textContent = ''; }, 2000);
    } catch {
      status.textContent = failed;
    }
  });

  controls.append(button, status);
  block.replaceWith(wrapper);
  wrapper.append(block, controls);
}
