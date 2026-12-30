// One question from the app: two sounds, which one is higher? Everything runs in the page.
const game = document.querySelector('.game')
const say = game.querySelector('.say'), [play, low, high] = game.querySelectorAll('button')
const text = game.dataset, notes = [...game.querySelectorAll('.note')], names = text.names.split(',')
const scale = [60, 62, 64, 65, 67, 69, 71, 72]
let audio, pair, answered = true

function tone(midi, at) {
  const hz = 440 * 2 ** ((midi - 69) / 12)
  for (const [part, level] of [[1, .32], [2, .12], [3, .05], [4, .02]]) {
    const osc = audio.createOscillator(), gain = audio.createGain()
    osc.frequency.value = hz * part
    gain.gain.setValueAtTime(0, at)
    gain.gain.linearRampToValueAtTime(level, at + .008)
    gain.gain.exponentialRampToValueAtTime(.0004, at + 1.1 / part ** .4)
    osc.connect(gain).connect(audio.destination)
    osc.start(at)
    osc.stop(at + 1.2)
  }
}

play.addEventListener('click', async () => {
  audio ??= new (window.AudioContext || window.webkitAudioContext)()
  await audio.resume()
  if (answered) {
    const first = Math.floor(Math.random() * 8)
    let second = first
    while (second === first) second = Math.floor(Math.random() * 8)
    pair = [first, second]
    answered = false
    notes.forEach(note => note.classList.remove('on'))
  }
  play.disabled = low.disabled = high.disabled = true
  say.textContent = text.listen
  pair.forEach((step, i) => tone(scale[step], audio.currentTime + .1 + i * .75))
  setTimeout(() => {
    say.textContent = text.ask
    play.textContent = text.again
    play.disabled = low.disabled = high.disabled = false
  }, 1500)
})

function answer(higher) {
  answered = true
  low.disabled = high.disabled = true
  const right = higher === pair[1] > pair[0]
  say.textContent = (right ? text.right : text.wrong) + ' ' + pair.map(step => names[step]).join(' → ')
  play.textContent = text.next
  notes.forEach((note, i) => {
    const y = 90 - pair[i] * 6
    note.querySelector('ellipse').setAttribute('cy', y)
    note.querySelector('.stem').setAttribute('d', pair[i] > 5 ? `M${note.dataset.x - 8} ${y + 2}v36` : `M${+note.dataset.x + 8} ${y - 2}v-36`)
    note.querySelector('.ledger').style.display = pair[i] ? 'none' : ''
    note.classList.add('on')
  })
}
low.addEventListener('click', () => answer(false))
high.addEventListener('click', () => answer(true))
