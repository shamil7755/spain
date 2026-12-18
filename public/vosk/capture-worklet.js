/*
 * Захват микрофона для распознавания (временная проверка голоса, voice-test.html).
 * Копит звук кусками по `size` отсчётов и отдаёт их в главный поток.
 * Выход у узла есть (тишина) и подключён к выходу звука: без этого Safari может
 * вообще не прокручивать узел, и распознаватель будет получать пустоту.
 */
class MnemoCapture extends AudioWorkletProcessor {
  constructor(options) {
    super()
    const size = options && options.processorOptions && options.processorOptions.size
    this.size = size > 0 ? size : 2048
    this.buf = new Float32Array(this.size)
    this.pos = 0
  }

  process(inputs) {
    const ch = inputs[0] && inputs[0][0]
    if (!ch) return true
    let off = 0
    while (off < ch.length) {
      const n = Math.min(ch.length - off, this.size - this.pos)
      this.buf.set(ch.subarray(off, off + n), this.pos)
      this.pos += n
      off += n
      if (this.pos === this.size) {
        this.port.postMessage(this.buf, [this.buf.buffer])
        this.buf = new Float32Array(this.size)
        this.pos = 0
      }
    }
    return true
  }
}

registerProcessor('mnemo-capture', MnemoCapture)
