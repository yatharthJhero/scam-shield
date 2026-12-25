"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { ApiError, getStats, type Problem } from "@/lib/api";
import { useLanguage } from "@/lib/i18n";
import type { RiskLevel, Stats } from "@/lib/types";
import { Bars, DailyChart } from "./Charts";
import { PageTitle } from "./PageTitle";

type State = { stats?: Stats; problem?: Problem; loadedAt?: Date };
const LEVELS: RiskLevel[] = ["high", "suspicious", "no_strong_signs", "not_enough_info"];
const largestFirst = (counts: Record<string, number>, names: Record<string, string>): [string, number][] =>
  Object.entries(counts)
    .sort((a, b) => b[1] - a[1])
    .map(([key, n]) => [names[key] ?? key, n]);

export function InsightsView() {
  const { t } = useLanguage();
  const [state, setState] = useState<State>({});
  const [slow, setSlow] = useState(false);

  const load = useCallback(async () => {
    const timer = setTimeout(() => setSlow(true), 4000);
    try {
      setState({ stats: await getStats(), loadedAt: new Date() });
    } catch (error) {
      setState({ problem: error instanceof ApiError ? error.problem : "server" });
    } finally {
      clearTimeout(timer);
      setSlow(false);
    }
  }, []);

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect -- the state changes only after the request ends
    void load();
  }, [load]);

  const { stats, problem, loadedAt } = state;
  return (
    <>
      <PageTitle title={t.insights.title} intro={t.insights.intro} />
      {problem && (
        <div role="alert" className="card p-5">
          <p>{t.errors[problem]}</p>
          <button type="button" className="button mt-3" onClick={() => { setState({}); void load(); }}>{t.errors.retry}</button>
        </div>
      )}
      {!problem && !stats && <p role="status" className="card p-5">{slow ? t.insights.waking : t.insights.loading}</p>}
      {stats?.total_checks === 0 && (
        <div className="card p-5">
          <p>{t.insights.empty}</p>
          <Link href="/" className="button mt-3">{t.insights.emptyAction}</Link>
        </div>
      )}
      {stats && loadedAt && stats.total_checks > 0 && <Numbers stats={stats} today={loadedAt} />}
    </>
  );
}

function Numbers({ stats, today }: { stats: Stats; today: Date }) {
  const { t } = useLanguage();
  const levels = LEVELS.map((level): [string, number] => [t.result.levels[level], stats.by_risk_level[level] ?? 0]);
  const types = largestFirst(stats.by_scam_type, t.result.types).slice(0, 8);
  const answers = (stats.feedback.correct ?? 0) + (stats.feedback.incorrect ?? 0);
  return (
    <div className="grid gap-5 md:grid-cols-2">
      <section className="card p-5 md:col-span-2">
        <p className="mb-4">
          <span className="text-4xl font-bold">{stats.total_checks.toLocaleString("en-IN")}</span> {t.insights.total}
        </p>
        <h2 className="text-xl font-bold">{t.insights.trend}</h2>
        <DailyChart daily={stats.daily} today={today} />
      </section>
      <section className="card p-5">
        <h2 className="mb-3 text-xl font-bold">{t.insights.byLevel}</h2>
        <Bars rows={levels} total={stats.total_checks} />
      </section>
      <section className="card p-5">
        <h2 className="mb-3 text-xl font-bold">{t.insights.byLanguage}</h2>
        <Bars rows={largestFirst(stats.by_language, t.insights.languages)} total={stats.total_checks} />
      </section>
      {types.length > 0 && (
        <section className="card p-5">
          <h2 className="mb-3 text-xl font-bold">{t.insights.byType}</h2>
          <Bars rows={types} total={types.reduce((sum, [, n]) => sum + n, 0)} />
        </section>
      )}
      <section className="card self-start p-5">
        <h2 className="mb-2 text-xl font-bold">{t.insights.feedbackTitle}</h2>
        <p>{answers ? t.insights.feedback(stats.feedback.correct ?? 0, answers) : t.insights.noFeedback}</p>
      </section>
    </div>
  );
}
