document.addEventListener("DOMContentLoaded", () => {
  const fileInput = document.querySelector(".file-input");
  const uploadBox = document.querySelector(".upload-box");
  if (fileInput && uploadBox) {
    uploadBox.addEventListener("click", () => fileInput.click());
    fileInput.addEventListener("change", () => {
      const names = Array.from(fileInput.files).map(file => file.name);
      const strong = uploadBox.querySelector("strong");
      const small = uploadBox.querySelector("small");
      strong.textContent = names.length ? `${names.length} file(s) selected` : "Add reference files";
      small.textContent = names.length ? names.join(", ") : "JPG, PNG, PDF, TXT, MP4, DOC, DOCX or ZIP · 25 MB total";
    });
  }
});
