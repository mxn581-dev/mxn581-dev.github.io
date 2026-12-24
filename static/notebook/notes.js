/* The server-rendered figures and captions stand alone. Only reveal controls
   after an example has successfully drawn its initial state. */
(() => {
  "use strict";

  function wings(find, say) {
    const a = find('[name="a"]'), b = find('[name="b"]');
    const route = find('[name="route"]'), progress = find('[name="progress"]');
    const cursor = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
    cursor.setAttribute('r', '7');
    cursor.setAttribute('class', 'cursor');
    find('svg').append(cursor);

    function draw(x, y) {
      // M7 positive-angle contact test, including the boundary.
      const cos = degrees => Math.cos(degrees * Math.PI / 180);
      const hit = x + 2*y >= 360 - 1e-10 && 2*x + y >= 360 - 1e-10 &&
        4*cos((x-y)/2) + 5*cos((x+y)/2) >= -1e-10;
      cursor.setAttribute('cx', 46 + 1.72*x);
      cursor.setAttribute('cy', 326 - 1.72*y);
      cursor.classList.toggle('blocked', hit);
      for (const [slider, angle, label] of [[a, x, 'a'], [b, y, 'b']]) {
        slider.value = angle.toFixed(2);
        const value = Number(slider.value) + '°';
        find('[data-' + label + ']').textContent = value;
        slider.setAttribute('aria-valuetext', value);
      }
      const free = route.value === 'free';
      progress.disabled = free;
      const percent = Number((Number(progress.value)/3).toFixed(1)) + '%';
      progress.setAttribute('aria-valuetext', percent);
      find('[data-progress]').textContent = free ? '—' : percent;
      const state = hit ? 'Contact · blocked' : x+y === 0 ? 'Flat' : 'Clear at this point';
      const turn = Math.max(x,y) - 150;
      const extra = turn > 0 ? ' ' + (x > y ? 'Left' : 'Right') + ' fold is ' +
        Number(turn.toFixed(2)) + '° above its start.' : '';
      say(state + '. a² + b² ≈ ' + Math.round(x*x+y*y).toLocaleString('en-US') + ' deg².' + extra);
    }

    function trace() {
      const step = Number(progress.value);
      if (route.value === 'free') return manual();
      if (route.value === 'straight') return draw(150-step/2, 150-step/2);
      // The original figure uses three linear segments, not a fitted curve.
      const knots = [[150,150],[166,122],[166,0],[0,0]];
      const k = Math.min(2, Math.floor(step/100)), t = step/100-k;
      draw(...knots[k].map((v,i) => v + t*(knots[k+1][i]-v)));
    }
    function manual() {
      route.value = 'free';
      draw(+a.value, +b.value);
    }
    a.oninput = b.oninput = manual;
    progress.oninput = trace;
    route.onchange = () => { progress.value = 0; trace(); };
    find('[data-contact]').onclick = () => {
      route.value = 'straight';
      progress.value = 36;
      trace();
    };
    trace();
  }

  function tokens(find, say) {
    const slider = find('[name="prefix"]');
    const lines = Array.from(find('ol').children);
    const words = lines.map(li => li.textContent.split(' '));
    function reveal() {
      const n = +slider.value;
      find('[data-count]').textContent = n;
      const matches = [];
      lines.forEach((li, i) => {
        const match = words[0].slice(0,n).every((w,j) => w === words[i][j]);
        li.classList.toggle('excluded', !match);
        if (match) matches.push(words[i]);
      });
      const verbs = matches.map(row => row[3]);
      // Count the Cartesian product of the still-possible words by position.
      let combinations = 1;
      for (let j = n; j < words[0].length; j++) {
        combinations *= new Set(matches.map(row => row[j])).size;
      }
      find('[data-chain]').textContent = matches.length + ' of ' + matches.length;
      find('[data-independent]').textContent = matches.length + ' of ' + combinations;
      for (const mode of ['ar','par']) {
        find('[data-' + mode + ']').replaceChildren(...words[0].map((word, i) => {
          const later = mode === 'ar' && i > n;
          const cell = document.createElement(i < n ? 'span' : later ? 'i' : 'b');
          cell.textContent = later ? '?' : word;
          return cell;
        }));
      }
      const prefix = words[0].slice(0,n).join(' ');
      say('“' + prefix + '” leaves ' + verbs.length + (n === 3 ? ' ending' : ' endings') +
        ' — ' + verbs.join(', ') + '. ' + matches.length + ' of ' + combinations + ' parallel combinations fit. ' + [
          '', 'A parallel guess could pair fox with flies. The next-token model gets to see the noun before choosing the verb.',
          'Red rules out bird and boat. The noun is still hidden in the parallel pass.',
          'Now both methods see fox before choosing the verb.'
        ][n]);
    }
    slider.oninput = reveal;
    reveal();
  }

  function timeline(find, say) {
    const time = find('[name="hour"]');
    // Hand-written teaching values. No patient records or trained model.
    const forecasts = [[4,12,21],[8,24,40],[6,18,32]];
    function forecast() {
      const k = +time.value;
      const scores = ['Score 0','Score 1','Score 1','?'];
      Array.from(find('[data-points]').children).forEach((el,i) => {
        el.textContent = i <= k ? scores[i] : '?';
      });
      find('[data-now]').setAttribute('transform', 'translate('+(47+94*k)+' 0)');
      const text = 'Hour ' + 6*k + '. Scores so far: ' + [0,1,1].slice(0,k+1).join(', ') + '.';
      find('title').textContent = text + ' Future scores are hidden.';
      Array.from(find('.bars').children).forEach((row,i) => {
        row.querySelector('meter').value = forecasts[k][i];
        row.querySelector('b').textContent = forecasts[k][i] + '%';
      });
      say(text + ' By hour ' + (6*k+24) + ' the example gives a ' + forecasts[k][1] +
        '% chance. Later observations are hidden.');
    }
    time.onchange = forecast;
    forecast();
  }

  function enroll(find, say) {
    const cut = find('[name="cut"]');
    function select() {
      let events = 0, total = 0;
      for (const group of find('.cohort').children) {
        const risk = +group.dataset.risk;
        const keep = risk >= parseInt(cut.value, 10);
        group.classList.toggle('excluded', !keep);
        group.setAttribute('aria-label', risk + '% group, ' + (keep ? 'included' : 'excluded'));
        if (keep) { total += 25; events += 25*risk/100; }
      }
      const rate = events/total;
      say(events + ' expected events / ' + total + ' enrolled = ' +
        Number((100*rate).toFixed(1)) + '% · ' + Number((rate/.2).toFixed(2)) + '× the all-stay frequency.');
    }
    cut.onchange = select;
    select();
  }

  function causal(find, say) {
    const slider = find('[name="missing"]');
    function update() {
      const value = +slider.value, effect = 6-value, y = 146 - 14*value;
      find('[data-score]').textContent = value;
      find('.missing').setAttribute('d', 'M46 90L239 ' + y);
      const label = find('[data-unknown]');
      label.textContent = 'What if · ' + value;
      find('#paths-title').textContent = 'Treated 4 to 6, other person 8 to 8. Assumed untreated endpoint for the first person: ' + value + '.';
      say('Observed comparison 6 − 8 = −2. Assumed effect 6 − ' + value + ' = ' +
        (effect > 0 ? '+' : '') + effect + '. The observed data stay fixed.');
    }
    slider.oninput = update;
    update();
  }

  function terminal(find, say) {
    const provider = find('[name="provider"]'), effort = find('[name="effort"]');
    const permission = find('[name="permission"]'), log = find('[data-log]');
    const yes = find('[data-yes]'), no = find('[data-no]'), run = find('[data-run]');
    let previous;
    function update(action) {
      const agent = provider.value;
      if (action === 'reset') {
        previous = null;
        provider.selectedIndex = effort.selectedIndex = permission.selectedIndex = 0;
        log.textContent = 'Task saved · ready for handoff';
        return update('ready');
      }
      if (previous && previous !== agent) log.textContent = previous + ' → ' + agent + ' · context continued';
      previous = agent;
      find('[data-banner]').textContent = agent + ' · ' + effort.value + ' effort · ' +
        permission.selectedOptions[0].text;
      const ask = action === 'run' && permission.value === 'ask';
      const reply = ask ? 'Allow this simulated test run?' :
        action === 'deny' ? 'Request declined. No test run.' :
        action === 'run' || action === 'allow' ? 'Simulated run complete. All three examples match.' :
        'Three assertions ready. The saved task is unchanged.';
      find('[data-answer]').textContent = agent + ' · ' + reply;
      yes.hidden = no.hidden = !ask;
      run.hidden = ask;
      if (ask) yes.focus();
      if (action === 'allow' || action === 'deny') run.focus();
      say(agent + ' · ' + reply + ' ' + (effort.selectedIndex ?
        'Higher effort is a preference here. The scripted answer stays the same.' :
        'Switch provider to pass along the saved example.'));
    }
    provider.onchange = effort.onchange = permission.onchange = () => update('ready');
    run.onclick = () => update('run');
    yes.onclick = () => update('allow');
    no.onclick = () => update('deny');
    find('[data-reset]').onclick = () => update('reset');
    update('reset');
  }

  const handlers = {wings, tokens, timeline, enroll, causal, terminal};
  document.querySelectorAll('figure[data-example]').forEach(figure => {
    const find = selector => figure.querySelector(selector);
    handlers[figure.dataset.example](find, text => { find('.readout').textContent = text; });
    find('.tools').hidden = false;
  });
})();
