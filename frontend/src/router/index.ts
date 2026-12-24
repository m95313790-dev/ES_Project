import { createRouter, createWebHistory } from 'vue-router'
import { useAuth } from '../stores/auth'
import { routeGuard, type GuardTarget } from './guards'

export const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/dashboard' },
    {
      path: '/login',
      name: 'login',
      component: () => import('../views/LoginView.vue'),
    },
    {
      path: '/signup',
      name: 'signup',
      component: () => import('../views/SignupView.vue'),
    },
    {
      path: '/register',
      redirect: '/signup',
    },
    {
      path: '/dashboard',
      name: 'dashboard',
      component: () => import('../views/DashboardView.vue'),
    },
    {
      path: '/books/:id',
      name: 'book-detail',
      component: () => import('../views/BookDetailView.vue'),
    },
    {
      path: '/shelf',
      name: 'shelf',
      component: () => import('../views/ShelfView.vue'),
    },
    {
      path: '/account',
      name: 'account',
      component: () => import('../views/AccountView.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/privacy',
      name: 'privacy',
      component: () => import('../views/PrivacyView.vue'),
    },
    {
      path: '/support',
      name: 'support',
      component: () => import('../views/SupportView.vue'),
    },
    {
      path: '/profile',
      name: 'profile',
      component: () => import('../views/ProfileView.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/admin',
      component: () => import('../components/layout/AdminShell.vue'),
      meta: { requiresAdmin: true },
      children: [
        {
          path: '',
          name: 'admin',
          component: () => import('../views/admin/AdminHomeView.vue'),
        },
        {
          path: 'books',
          name: 'admin-books',
          component: () => import('../views/admin/AdminBooksView.vue'),
        },
        {
          path: 'books/:id',
          name: 'admin-book-detail',
          component: () => import('../views/admin/AdminBookDetailView.vue'),
        },
      ],
    },
    {
      path: '/forbidden',
      name: 'forbidden',
      component: () => import('../views/ForbiddenView.vue'),
    },
    { path: '/:pathMatch(.*)*', redirect: '/dashboard' },
  ],
})

router.beforeEach((to) => {
  const auth = useAuth()
  const redirect = routeGuard(
    { meta: to.meta as GuardTarget['meta'] },
    { authenticated: auth.isAuthenticated.value, isAdmin: auth.isAdmin.value },
  )
  return redirect ?? true
})
