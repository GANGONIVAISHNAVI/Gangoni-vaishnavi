// document.addEventListener("DOMContentLoaded", () => {
//   const btn = document.getElementById("btnExtract");
//   if (!btn) return;

//   btn.addEventListener("click", async () => {
//     const textarea = document.querySelector("textarea[name='free_text']");
//     const text = textarea ? textarea.value : "";
//     const tokenEl = document.querySelector("input[name='csrfmiddlewaretoken']");
//     const token = tokenEl ? tokenEl.value : "";

//     const form = new FormData();
//     form.append("text", text);

//     const res = await fetch("/api/extract/", {
//       method: "POST",
//       headers: { "X-CSRFToken": token },
//       body: form
//     });
//     const data = await res.json();
//     const host = document.getElementById("extractResults");
//     host.innerHTML = `<div class="mt-3">
//       <div class="font-medium">Detected items:</div>
//       <ul class="list-disc ml-5">${data.items.map(i => `<li>${i.drug_name}${i.dosage ? ' — ' + i.dosage : ''}</li>`).join("")}</ul>
//     </div>`;
//   });
// });


// document.addEventListener("DOMContentLoaded", () => {
//   const btn = document.getElementById("btnExtract");
//   if (!btn) return;

//   btn.addEventListener("click", async () => {
//     const textarea = document.querySelector("textarea[name='free_text']");
//     const text = textarea ? textarea.value : "";
//     const tokenEl = document.querySelector("input[name='csrfmiddlewaretoken']");
//     const token = tokenEl ? tokenEl.value : "";

//     const form = new FormData();
//     form.append("text", text);

//     const res = await fetch("/api/extract/", {
//       method: "POST",
//       headers: { "X-CSRFToken": token },
//       body: form
//     });
//     const data = await res.json();
//     const host = document.getElementById("extractResults");
//     host.innerHTML = `<div class="space-y-3">
//       <h2 class="text-xl font-semibold text-blue-700">Detected Medicines:</h2>
//       <ul class="list-disc list-inside space-y-1 text-gray-800">
//         ${data.items.map(i => 
//           `<li><span class="font-medium text-gray-900">${i.drug_name}</span>${i.dosage ? ' — ' + i.dosage : ''}</li>`
//         ).join("")}
//       </ul>
//     </div>`;
//   });
// });