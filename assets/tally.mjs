// STY-VOTE-013 and STY-VOTE-015. This example assumes a valid roll, full turnout,
// no other chambers and a charter that permits a second poll.
export function count(heads, yes, no) {
  if (![heads, yes, no].every(Number.isSafeInteger) || heads < 0 || heads > 10000 ||
      yes < 100 || yes > 200 || no < 100 || no > 200) throw new RangeError("Invalid seats or weight");
  const points = heads * yes;
  const total = points + (10000 - heads) * no;
  const code = 3 * heads < 20000 ? "REJECTED" : 3 * points < 2 * total ? "RECONFIRM" : "RATIFIED";
  return { heads, points, total, code };
}

function activate(example) {
  const find = name => example.querySelector("#" + name);
  const slider = find("seats");
  const yes = find("for-weight");
  const no = find("against-weight");
  const integer = new Intl.NumberFormat("en");
  const percent = new Intl.NumberFormat("en", { style: "percent", maximumFractionDigits: 2 });
  const messages = {
    REJECTED: "The motion fails. Fewer than two thirds of eligible people voted in favor.",
    RECONFIRM: "A second vote is required. Support reaches two thirds by people only. The same electorate can confirm after 4,320 blocks.",
    RATIFIED: "Both thresholds pass. The motion is ratified. The authorized signers must still carry it out."
  };
  function meter(name, top, total) {
    find(name + "-bar").style.width = (100 * top / total) + "%";
    find(name + "-value").textContent = percent.format(top / total);
    find(name + "-counts").textContent = integer.format(top) + " / " + integer.format(total);
  }
  function update() {
    const r = count(slider.valueAsNumber, Number(yes.value), Number(no.value));
    find("in-favor").textContent = integer.format(r.heads);
    meter("people", r.heads, 10000);
    meter("weight", r.points, r.total);
    find("decision").textContent = messages[r.code];
  }
  example.addEventListener("input", update);
  example.addEventListener("click", event => {
    const button = event.target.closest("button[data-seats]");
    if (!button) return;
    slider.value = button.dataset.seats;
    yes.value = "100";
    no.value = "200";
    update();
  });
  update();
  find("adjust").hidden = false;
}

if (typeof document !== "undefined") activate(document.querySelector("#vake"));
