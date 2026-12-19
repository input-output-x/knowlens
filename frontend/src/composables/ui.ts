import { ref, watchEffect } from "vue";
export const en = ref(localStorage.lang === "en");
export const dark = ref(localStorage.theme === "dark");
export const t = (zh: string, eng: string) => (en.value ? eng : zh);
watchEffect(() => {
  localStorage.lang = en.value ? "en" : "zh";
  document.documentElement.lang = en.value ? "en" : "zh-CN";
  localStorage.theme = dark.value ? "dark" : "light";
  document.documentElement.classList.toggle("dark", dark.value);
});
