import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/login',
      name: 'login',
      component: () => import('../views/LoginView.vue'),
      meta: { requiresGuest: true }
    },
    {
      path: '/register',
      name: 'register',
      component: () => import('../views/RegisterView.vue'),
      meta: { requiresGuest: true }
    },
    {
      path: '/',
      name: 'home',
      redirect: () => {
        const authStore = useAuthStore()
        if (!authStore.isAuthenticated) return '/login'
        
        switch (authStore.user?.role) {
          case 'admin': return '/admin'
          case 'doctor':
          case 'nurse': return '/medical'
          case 'patient': return '/patient'
          default: return '/login'
        }
      }
    },
    {
      path: '/admin',
      name: 'admin',
      component: () => import('../views/AdminDashboard.vue'),
      meta: { requiresAuth: true, role: 'admin' }
    },
    {
      path: '/medical',
      name: 'medical',
      component: () => import('../views/DoctorDashboard.vue'),
      meta: { requiresAuth: true, role: ['doctor', 'nurse'] }
    },
    {
      path: '/patient',
      name: 'patient',
      component: () => import('../views/PatientDashboard.vue'),
      meta: { requiresAuth: true, role: 'patient' }
    }
  ]
})

router.beforeEach((to, from, next) => {
  const authStore = useAuthStore()
  const isAuthenticated = authStore.isAuthenticated

  if (to.meta.requiresAuth && !isAuthenticated) {
    next('/login')
  } else if (to.meta.requiresGuest && isAuthenticated) {
    next('/')
  } else if (to.meta.role) {
    const roles = Array.isArray(to.meta.role) ? to.meta.role : [to.meta.role]
    if (authStore.user && roles.includes(authStore.user.role)) {
      next()
    } else {
      next('/') // Redirect to their proper dashboard
    }
  } else {
    next()
  }
})

export default router
