"use client";

import { learn } from "@/content/learn";
import { useLanguage } from "@/lib/i18n";
import { PageTitle } from "./PageTitle";

export function LearnView() {
  const { lang } = useLanguage();
  const c = learn[lang];
  return (
    <>
      <PageTitle title={c.title} intro={c.intro} />
      <section>
        <h2 className="mb-3 text-2xl font-bold">{c.habitsTitle}</h2>
        <ol className="card divide-y divide-line">
          {c.habits.map((habit) => (
            <li key={habit.title} className="px-4 py-3 md:grid md:grid-cols-[2fr_3fr] md:gap-6">
              <h3 className="text-lg font-bold">{habit.title}</h3>
              <p>{habit.text}</p>
            </li>
          ))}
        </ol>
      </section>

      <h2 className="mt-10 text-2xl font-bold">{c.lessonsTitle}</h2>
      <p className="mb-3 text-muted">{c.lessonsNote}</p>
      <div className="space-y-2">
        {c.lessons.map((lesson, index) => (
          <details key={lesson.id} id={lesson.id} open={index === 0} className="card">
            <summary className="min-h-12 cursor-pointer px-4 py-3 text-lg font-semibold">{lesson.title}</summary>
            <div className="grid gap-5 px-4 pb-5 md:grid-cols-2">
              <div className="space-y-4">
                <div>
                  <h3 className="font-bold">{c.exampleLabel}</h3>
                  <blockquote className="mt-1 rounded-md border border-line bg-ground p-3">{lesson.example}</blockquote>
                </div>
                <div>
                  <h3 className="font-bold">{c.trickLabel}</h3>
                  <p>{lesson.trick}</p>
                </div>
              </div>
              <div className="space-y-4">
                <div>
                  <h3 className="font-bold">{c.signsLabel}</h3>
                  <ul className="list-disc pl-5">
                    {lesson.signs.map((sign) => <li key={sign}>{sign}</li>)}
                  </ul>
                </div>
                <div>
                  <h3 className="font-bold">{c.insteadLabel}</h3>
                  <p>{lesson.instead}</p>
                </div>
              </div>
            </div>
          </details>
        ))}
      </div>
    </>
  );
}
