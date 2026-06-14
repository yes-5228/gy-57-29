<template>
  <section class="view">
    <header class="view-header">
      <div>
        <p class="eyebrow">Coach</p>
        <h2>教练管理</h2>
      </div>
    </header>

    <div class="split">
      <div class="form-stack">
        <form class="panel form" @submit.prevent="submitCoach">
          <h3>新增教练</h3>
          <label>姓名<input v-model="coachForm.name" required /></label>
          <label>电话<input v-model="coachForm.phone" required /></label>
          <label>车牌<input v-model="coachForm.car_no" required /></label>
          <label>擅长项目<input v-model="specialtiesText" placeholder="科目二, 科目三" /></label>
          <button class="primary" type="submit">
            <UserPlus :size="18" />
            保存教练
          </button>
        </form>

        <form class="panel form" @submit.prevent="submitVacation">
          <h3>提交休假</h3>
          <label>
            教练
            <select v-model.number="vacationForm.coach_id" required>
              <option value="" disabled>选择教练</option>
              <option v-for="coach in activeCoaches" :key="coach.id" :value="coach.id">
                {{ coach.name }}
              </option>
            </select>
          </label>
          <label>
            开始时间
            <input v-model="vacationForm.start_time" type="datetime-local" required />
          </label>
          <label>
            结束时间
            <input v-model="vacationForm.end_time" type="datetime-local" required />
          </label>
          <label>
            休假原因
            <input v-model="vacationForm.reason" placeholder="可选，如：年假、病假" />
          </label>
          <button class="primary" type="submit">
            <CalendarOff :size="18" />
            提交休假
          </button>
          <p v-if="vacationMessage" class="message">{{ vacationMessage }}</p>
        </form>
      </div>

      <div class="list-stack">
        <section class="panel list-panel">
          <h3>教练列表</h3>
          <table>
            <thead>
              <tr>
                <th>教练</th>
                <th>车辆</th>
                <th>项目</th>
                <th>状态</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="coach in coaches" :key="coach.id">
                <td>{{ coach.name }}<br /><small>{{ coach.phone }}</small></td>
                <td>{{ coach.car_no }}</td>
                <td>{{ coach.specialties.join('、') || '-' }}</td>
                <td>{{ coach.active ? '在岗' : '停用' }}</td>
                <td>
                  <button class="ghost" @click="toggle(coach)">
                    <Power :size="16" />
                    {{ coach.active ? '停用' : '启用' }}
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </section>

        <section class="panel list-panel">
          <h3>休假记录</h3>
          <EmptyState v-if="vacations.length === 0" />
          <table v-else>
            <thead>
              <tr>
                <th>教练</th>
                <th>休假时段</th>
                <th>原因</th>
                <th>状态</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="v in vacations" :key="v.id">
                <td>{{ v.coach_name }}</td>
                <td>
                  {{ formatDateTime(v.start_time) }}
                  <br />
                  <small>至 {{ formatDateTime(v.end_time) }}</small>
                </td>
                <td>{{ v.reason || '-' }}</td>
                <td>
                  <span :class="['badge', v.status]">{{
                    v.status === 'active' ? '休假中' : '已取消'
                  }}</span>
                </td>
                <td>
                  <button
                    class="ghost danger"
                    :disabled="v.status !== 'active'"
                    @click="cancelVacation(v.id)"
                  >
                    <XCircle :size="16" />
                    取消
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </section>
      </div>
    </div>
  </section>
</template>

<script setup>
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { CalendarOff, Power, UserPlus, XCircle } from 'lucide-vue-next'
import EmptyState from '../components/EmptyState.vue'
import { coachApi } from '../api/modules'
import { addDays, formatDateTime, toLocalInputValue } from '../utils/date'

const props = defineProps({
  coaches: {
    type: Array,
    default: () => [],
  },
  refreshToken: {
    type: Number,
    default: 0,
  },
})

const emit = defineEmits(['changed'])

const specialtiesText = ref('')
const coachForm = reactive({
  name: '',
  phone: '',
  car_no: '',
})

const vacations = ref([])
const vacationMessage = ref('')
const initialVacationStart = addDays(new Date(), 1)
const vacationForm = reactive({
  coach_id: '',
  start_time: toLocalInputValue(initialVacationStart),
  end_time: toLocalInputValue(addDays(initialVacationStart, 1)),
  reason: '',
})

const activeCoaches = computed(() => props.coaches.filter((coach) => coach.active))

async function submitCoach() {
  await coachApi.create({
    ...coachForm,
    specialties: specialtiesText.value.split(',').map((item) => item.trim()).filter(Boolean),
    active: true,
  })
  coachForm.name = ''
  coachForm.phone = ''
  coachForm.car_no = ''
  specialtiesText.value = ''
  emit('changed')
}

async function toggle(coach) {
  await coachApi.setActive(coach.id, !coach.active)
  emit('changed')
}

async function loadVacations() {
  vacations.value = await coachApi.listVacations()
}

async function submitVacation() {
  vacationMessage.value = ''
  try {
    await coachApi.createVacation({
      coach_id: vacationForm.coach_id,
      start_time: new Date(vacationForm.start_time).toISOString(),
      end_time: new Date(vacationForm.end_time).toISOString(),
      reason: vacationForm.reason || undefined,
    })
    vacationMessage.value = '休假已提交'
    vacationForm.reason = ''
    await loadVacations()
    emit('changed')
  } catch (error) {
    vacationMessage.value = error.message
  }
}

async function cancelVacation(id) {
  vacationMessage.value = ''
  try {
    await coachApi.cancelVacation(id, '管理员取消休假')
    vacationMessage.value = '休假已取消'
    await loadVacations()
    emit('changed')
  } catch (error) {
    vacationMessage.value = error.message
  }
}

onMounted(loadVacations)
watch(() => props.refreshToken, loadVacations)
</script>

<style scoped>
.split {
  display: flex;
  gap: 24px;
  align-items: flex-start;
}

.form-stack,
.list-stack {
  display: flex;
  flex-direction: column;
  gap: 20px;
  flex: 1;
}

.badge {
  display: inline-block;
  padding: 4px 10px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 600;
}

.badge.active {
  background: #fff7ed;
  color: #c2410c;
}

.badge.cancelled {
  background: #f3f4f6;
  color: #6b7280;
}
</style>
