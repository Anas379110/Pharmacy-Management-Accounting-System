<template>
  <div class="shell">
    <aside class="sidebar">
      <div class="brand-block">
        <h1>{{ $t("app.name") }}</h1>
        <p>{{ $t("app.tagline") }}</p>
      </div>
      <nav>
        <NuxtLink to="/" :class="{ active: route.path === '/' }">{{ $t("nav.dashboard") }}</NuxtLink>
        <NuxtLink to="/products" :class="{ active: route.path === '/products' }">{{ $t("nav.products") }}</NuxtLink>
        <NuxtLink to="/inventory" :class="{ active: route.path === '/inventory' }">{{ $t("nav.inventory") }}</NuxtLink>
        <NuxtLink to="/sales" :class="{ active: route.path === '/sales' }">{{ $t("nav.sales") }}</NuxtLink>
        <NuxtLink to="/purchases" :class="{ active: route.path === '/purchases' }">{{ $t("nav.purchases") }}</NuxtLink>
        <NuxtLink to="/accounts" :class="{ active: route.path === '/accounts' }">{{ $t("nav.accounts") }}</NuxtLink>
        <NuxtLink to="/reports" :class="{ active: route.path === '/reports' }">{{ $t("nav.reports") }}</NuxtLink>
      </nav>
      <div class="sidebar-foot">
        <button class="lang-switch" @click="toggleLocale">
          {{ otherLocaleLabel }}
        </button>
        <button class="lang-switch" @click="logout">{{ $t("nav.logout") }}</button>
      </div>
    </aside>
    <main class="main">
      <slot />
    </main>
  </div>
</template>

<script setup lang="ts">
const route = useRoute();
const { locale, locales, setLocale } = useI18n();
const auth = useAuthStore();

const otherLocaleLabel = computed(() => {
  const other = locales.value.find((l) => l.code !== locale.value);
  return other ? other.name : "English";
});

function toggleLocale() {
  const other = locales.value.find((l) => l.code !== locale.value);
  if (other) setLocale(other.code);
}

function logout() {
  auth.clear();
  navigateTo("/login");
}
</script>
