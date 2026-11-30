/** Typed course catalog chatbot. All requests proxy through Nuxt/Nitro. */
export type CourseChatSource = {
  slug: string
  title: string
  category: string | null
  level: 'beginner' | 'intermediate' | 'advanced'
  duration_hours: number | null
  url: string
}

export type CourseChatResponse = {
  success: true
  message: string
  data: {
    answer: string
    mode: 'rag_llm' | 'extractive'
    sources: CourseChatSource[]
    total_sources: number
  }
}

export function useCourseChatbot() {
  const ask = (question: string) =>
    $fetch<CourseChatResponse>('/api/mp/chatbot/ask', {
      method: 'POST',
      body: { question },
    })
  return { ask }
}
