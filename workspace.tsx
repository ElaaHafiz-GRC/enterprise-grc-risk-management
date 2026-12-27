import { useState } from "react";
import {
  Shell,
  Stats,
  useLab,
  Queue,
  Facts,
  Choose,
  Input,
  Badge,
  Props,
  Fields,
} from "./lab";
const map: Fields = {
  "PR.AA-05": "CC6.3",
  "PR.DS-11": "A1.3 (recovery testing)",
  "ID.AM-01": "CC6.1 (asset scope)",
  "PR.PS-04": "CC7.2",
  "PR.PS-02": "CC7.1",
  "PR.DS-01": "CC6.1",
  "PR.DS-02": "CC6.7",
  "ID.RA-01": "CC7.1",
  "PR.AA-01": "CC6.2",
};
const special: Fields = {
  "1": "PR.DS-02",
  "2": "PR.AA-05",
  "3": "PR.DS-11",
  "4": "PR.AT-01",
  "5": "PR.DS-01",
  "6": "PR.DS-01",
  "7": "ID.AM-01",
  "8": "PR.DS-11",
};
export default function Risk(p: Props) {
  const lab = useLab(1),
    { get, update, id } = lab,
    [view, V] = useState("Exposure"),
    [cell, C] = useState(""),
    [why, W] = useState(""),
    [owner, O] = useState(""),
    [evidence, E] = useState("");
  const controls = p.rows.filter((x) => x.kind === "Controls");
  const risks = p.rows
    .filter((x) => x.kind === "Risks")
    .map((x) => {
      const a = x.data,
        b = get(x.id),
        dep = a.Owner,
        policy = get("policy:" + dep);
      const appetite = Number(
        policy.limit ||
          p.rows.find((y) => y.kind === "Risk appetite" && y.data.Name === dep)
            ?.data["Maximum residual"] ||
          10,
      );
      const tolerance = Number(policy.tolerance || Math.min(25, appetite + 4));
      const l = +a.Likelihood,
        i = +a.Impact,
        r = Number(b.likelihood || a["Residual likelihood"]),
        after = r * i;
      const status =
        after > tolerance
          ? "Above tolerance"
          : after > appetite
            ? "Above appetite"
            : "Within appetite";
      const control =
        controls.find(
          (c) =>
            c.data.Owner === dep &&
            (special[x.id]
              ? c.data["NIST CSF 2.0"] === special[x.id]
              : c.data.Name === a.Name),
        ) || controls.find((c) => c.data.Owner === dep);
      const accepted = b.treatment === "Accepted" && after <= appetite;
      return {
        id: x.id,
        a,
        b,
        dep,
        control,
        l,
        i,
        r,
        appetite,
        tolerance,
        after,
        before: +a["Residual likelihood"] * i,
        accepted,
        name: a.Name,
        rank: after,
        status,
        meta:
          dep +
          " · " +
          after +
          "/25 · " +
          (accepted
            ? "Accepted"
            : b.treatment === "Accepted"
              ? "Reopen acceptance"
              : b.treatment || "Unassigned"),
      };
    });
  const x = risks.find((t) => t.id === id)!,
    { a, b, dep, l, i, r, after, before, appetite, tolerance, control } = x;
  const c = control?.data || {},
    ck = "control:" + control?.id,
    test = get(ck);
  const impact = [5, 4, 3, 2, 1],
    levels = [1, 2, 3, 4, 5];
  const above = risks.filter((t) => t.after > t.appetite).length;
  const filtered = risks.filter(
    (t) =>
      !cell ||
      ["Inherent", "Residual"].some(
        (k) => cell === k + " " + (k === "Inherent" ? t.l : t.r) + " × " + t.i,
      ),
  );
  function select(n: number) {
    lab.select(n);
    W("");
    O("");
    E("");
    lab.fail("");
  }
  function decide(action: string) {
    if (action === "Accepted" && after > appetite)
      return lab.fail(
        "Above appetite. Reduce exposure or escalate to the committee.",
      );
    if (!why.trim() || !(owner.trim() || b.owner))
      return lab.fail("Record the accountable owner and rationale.");
    update(
      id,
      { treatment: action, reason: why.trim(), owner: owner.trim() || b.owner },
      "#" + id + " " + action + " · " + why,
    );
  }
  function matrix(k: string) {
    return (
      <article>
        <h2>{k} exposure</h2>
        <div className="matrix3">
          <b>Impact ↑</b>
          {impact.map((y) => (
            <div key={y}>
              <span>{y}</span>
              {levels.map((z) => {
                const n = risks.filter(
                    (t) => t.i === y && (k === "Inherent" ? t.l : t.r) === z,
                  ).length,
                  key = k + " " + z + " × " + y;
                return (
                  <button
                    className={
                      "tile " +
                      (y * z >= 15 ? "bad" : y * z >= 8 ? "warn" : "good")
                    }
                    key={key}
                    aria-pressed={cell === key}
                    aria-label={
                      k + " likelihood " + z + " impact " + y + " count " + n
                    }
                    onClick={() => C(cell === key ? "" : key)}
                  >
                    {n || "–"}
                  </button>
                );
              })}
            </div>
          ))}
          <div>
            <span />
            {levels.map((j) => (
              <span key={j}>{j}</span>
            ))}
          </div>
          <b>Likelihood →</b>
        </div>
      </article>
    );
  }
  const record = {
    Risk: id + " / " + x.name,
    Owner: b.owner || dep,
    Inherent: String(l * i),
    "Baseline residual": String(before),
    "Simulated residual": String(after),
    Appetite: String(appetite),
    Tolerance: String(tolerance),
    Exposure: x.status,
    Treatment: x.accepted
      ? "Accepted"
      : b.treatment === "Accepted"
        ? "Acceptance requires review"
        : b.treatment || "Undecided",
    Rationale: b.reason || "Pending",
    Control: control ? "#" + control.id + " " + c.Name : "No link",
    Evidence: test.evidence || c?.Evidence || "Missing",
    Effectiveness: test.result || c?.Assessment || "Unknown",
    Action: a.Remediation + " / " + (b.action || a.Status),
    Due: a.Due,
    Escalation:
      after > tolerance
        ? "Executive review"
        : after > appetite
          ? "Committee review"
          : "Department",
    Portfolio: above + " of " + risks.length + " above appetite",
  };
  return (
    <Shell
      {...p}
      title="Risk committee"
      report="Risk committee decision"
      area="risk"
      lab={lab}
      record={record}
      guide="Inspect supplier exposure at 20. Try accepting above appetite. Reduce residual likelihood to 1, record the owner and rationale and compare both matrices. A closed action does not erase the risk."
    >
      <Stats
        items={[
          ["Above appetite", above, "of " + risks.length + " risks"],
          [
            "Beyond tolerance",
            risks.filter((t) => t.after > t.tolerance).length,
            "Executive review",
          ],
          [
            "Closed actions",
            risks.filter((t) => (t.b.action || t.a.Status) === "Closed").length,
            "Risk remains assessed",
          ],
          [
            "Accepted",
            risks.filter((t) => t.accepted).length,
            "Within mandate",
          ],
        ]}
      />
      <nav className="labnav">
        {["Exposure", "Policy", "Linked control"].map((k) => (
          <button key={k} aria-pressed={view === k} onClick={() => V(k)}>
            {k}
          </button>
        ))}
      </nav>
      <div className="split">
        <div className="stack">
          {view === "Exposure" ? (
            <>
              <div className="twins">
                {matrix("Inherent")}
                {matrix("Residual")}
              </div>
              <small>
                Counts by cell · low 1–7 / moderate 8–14 / high 15–25.{" "}
                {cell && <button onClick={() => C("")}>Clear {cell}</button>}
              </small>
            </>
          ) : view === "Policy" ? (
            <article>
              <h2>{dep} mandate</h2>
              <Choose
                name="Risk appetite"
                value={String(appetite)}
                options={Array.from({ length: 25 }, (_, j) => j + 1)}
                on={(s) =>
                  update(
                    "policy:" + dep,
                    { limit: s, tolerance: String(Math.max(+s, tolerance)) },
                    dep + " appetite " + s,
                  )
                }
              />
              <Choose
                name="Tolerance ceiling"
                value={String(tolerance)}
                options={Array.from(
                  { length: 26 - appetite },
                  (_, j) => j + appetite,
                )}
                on={(s) =>
                  update(
                    "policy:" + dep,
                    { tolerance: s },
                    dep + " tolerance " + s,
                  )
                }
              />
              <p>
                Above appetite requires committee review. Above tolerance routes
                to executives. Raising appetite also raises a lower ceiling.
                Reassess prior acceptances after a policy change.
              </p>
            </article>
          ) : (
            <article>
              <h2>Control & evidence</h2>
              {control ? (
                <>
                  <Facts
                    data={{
                      Control: record.Control,
                      "NIST CSF 2.0": c["NIST CSF 2.0"],
                      "ISO 27001": c["ISO 27001:2022"],
                      "SOC 2": map[c["NIST CSF 2.0"]] || "No direct suggestion",
                      Evidence: record.Evidence,
                      Assessment: record.Effectiveness,
                    }}
                  />
                  <small>
                    Illustrative topic associations only. Validate scope and
                    evidence independently for each framework.
                  </small>
                  <Input name="Retest evidence" value={evidence} on={E} />
                  <div className="pair">
                    {["Effective", "Partial", "Missing"].map((s) => (
                      <button
                        key={s}
                        onClick={() =>
                          evidence.trim()
                            ? update(
                                ck,
                                { evidence, result: s },
                                ck + " retest " + s + " · " + evidence,
                              )
                            : lab.fail("Provide retest evidence first.")
                        }
                      >
                        Retest {s}
                      </button>
                    ))}
                  </div>
                </>
              ) : (
                <p>No linked control</p>
              )}
            </article>
          )}
          <Queue
            list={filtered}
            select={select}
            id={id}
            title="Risk register"
          />
        </div>
        <article tabIndex={-1} id="inspect">
          <section>
            <h2>
              #{id} · {x.name}
            </h2>
            <Badge text={x.status} />
          </section>
          <div className="tally">
            Inherent <b>{l * i}</b> Baseline <b>{before}</b> Scenario{" "}
            <b>{after}</b>
          </div>
          <div className="notice">
            {record.Escalation} · {dep} · Appetite {appetite} / tolerance{" "}
            {tolerance}
          </div>
          <Choose
            name="Residual likelihood"
            value={String(r)}
            options={levels.slice(0, l)}
            on={(s) =>
              update(id, { likelihood: s }, "#" + id + " residual " + +s * i)
            }
          />
          <div className="pair">
            <Input name="Accountable owner" value={owner} on={O} />
            <Input name="Decision rationale" value={why} on={W} />
          </div>
          <div className="tools3">
            {["Mitigate", "Transfer", "Avoid", "Accepted", "Escalate"].map(
              (t) => (
                <button key={t} onClick={() => decide(t)}>
                  {t === "Accepted" ? "Accept risk" : t}
                </button>
              ),
            )}
          </div>
          <Facts
            data={{
              Treatment: record.Treatment,
              Owner: record.Owner,
              Action: record.Action,
              Due: a.Due,
              Control: record.Control,
              Retest: record.Effectiveness,
            }}
          />
          <button
            className="go"
            onClick={() =>
              update(id, { action: "Closed" }, "#" + id + " closed action only")
            }
            disabled={(b.action || a.Status) === "Closed"}
          >
            Close action
          </button>{" "}
          <button onClick={() => V("Linked control")}>Inspect evidence</button>
          <p>
            Closure and treatment do not automatically change the score. A
            simulated score change requires analyst judgment.
          </p>
        </article>
      </div>
    </Shell>
  );
}
