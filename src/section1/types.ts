export type Section1Settings = {
  panel: {
    heading: string
    hint: string
  }
  topics: {
    count: number
    titleFormat: string
    /** Тема урока по курсу «Полиглот» — показывается вместо «Урок N» (номер и так виден слева). */
    titles?: string[]
  }
}

export type Section1Topic = {
  id: string
  title: string
}
