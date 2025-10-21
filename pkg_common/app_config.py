

app_config = {
  'ocr': {
    'type': 'paddle_ocr_local'
  },
  'pdf': {
    'image': {
      'conditions': {
        'cond': 'k > 0.6',
        'result': [40, 0, 0, 100]
      }
    },
    'text': {

    },
    'stream': {

    }
  }
}