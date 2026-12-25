export function PageTitle({ title, intro }: { title: string; intro?: string }) {
  return (
    <div className="mb-8 max-w-3xl">
      <h1 className="text-3xl font-bold tracking-tight sm:text-4xl">{title}</h1>
      {intro && <p className="mt-3 text-lg text-muted">{intro}</p>}
    </div>
  );
}
