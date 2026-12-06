type Evidence = {
  id: string;
  title: string;
  result: string;
  scope: string;
  figure: { src: string; width: number; height: number; alt: string };
  table: { caption: string; columns: string[]; rows: string[][] };
  report: string;
  data: string;
};

export function ResearchEvidence({ evidence, heading: Heading }: {
  evidence: Evidence;
  heading: "h4" | "h5";
}) {
  const { id, title, result, scope, figure, table, report, data } = evidence;

  return (
    <section id={id} aria-labelledby={`${id}-title`} style={{ scrollMarginTop: 88 }}>
      <Heading id={`${id}-title`}>{title}</Heading>
      <p>{result}</p>
      <a href={figure.src} aria-label={`Open the full-size figure for ${title}`}>
        <img src={figure.src} width={figure.width} height={figure.height} alt={figure.alt}
          loading="lazy" style={{ display: "block", width: "100%", height: "auto" }} />
      </a>
      <p>{scope}</p>
      <div style={{ overflowX: "auto", maxWidth: "100%" }}>
        <table style={{ width: "100%", fontVariantNumeric: "tabular-nums" }}>
          <caption>{table.caption}</caption>
          <thead><tr>{table.columns.map((column) => <th key={column} scope="col">{column}</th>)}</tr></thead>
          <tbody>
            {table.rows.map(([label, ...values]) => (
              <tr key={label}><th scope="row">{label}</th>
                {values.map((value, index) => <td key={table.columns[index + 1]}>{value}</td>)}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p><a href={report}>Methods and replay</a>{" · "}<a href={data}>Download results</a></p>
    </section>
  );
}
