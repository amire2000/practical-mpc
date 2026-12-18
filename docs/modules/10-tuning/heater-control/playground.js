const heaterForm = document.querySelector("#heater-playground");
if (heaterForm) {
  const chart = document.querySelector("#heater-curve");
  const output = heaterForm.querySelector("output");
  const predict = (power, duration) => {
    const temperatures = [20];
    for (let second = 0; second < duration + 60; second++) {
      const temperature = temperatures.at(-1);
      const heaterPower = second < duration ? power : 0;
      temperatures.push(temperature + (heaterPower - (temperature - 20)) / 100);
    }
    return temperatures;
  };

  heaterForm.addEventListener("submit", (event) => {
    event.preventDefault();
    const power = heaterForm.elements.power.valueAsNumber;
    const duration = heaterForm.elements.duration.valueAsNumber;
    const temperatures = predict(power, duration);
    const end = temperatures.length - 1;
    const x = (second) => 45 + 475 * second / end;
    const y = (temperature) => 180 - 150 * (temperature - 20) / 30;
    chart.querySelector("polyline").setAttribute("points",
      temperatures.map((temperature, second) => `${x(second)},${y(temperature)}`).join(" "));
    const switchLine = chart.querySelector("[data-switch]");
    switchLine.setAttribute("x1", x(duration));
    switchLine.setAttribute("x2", x(duration));
    chart.querySelector("[data-end]").textContent = `${end} s`;
    output.textContent = `At switch-off: ${temperatures[duration].toFixed(1)} °C. After cooling: ${temperatures.at(-1).toFixed(1)} °C.`;
  });
  heaterForm.querySelector("button").disabled = false;
  heaterForm.requestSubmit();
}
