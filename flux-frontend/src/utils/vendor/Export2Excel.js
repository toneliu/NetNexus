import { utils, write, writeFile } from 'xlsx'
import { saveAs } from 'file-saver'

function export_json_to_excel({ header, data, filename = 'excel-list', autoWidth = true }) {
  const ws = utils.aoa_to_sheet([header, ...data])
  if (autoWidth) {
    const colWidth = data.map(row => row.map(val => {
      if (val == null) {
        return 10
      } else if (val.toString().charCodeAt(0) > 255) {
        return val.toString().length * 2
      } else {
        return val.toString().length
      }
    }))
    const result = colWidth[0]
    for (let i = 1; i < colWidth.length; i++) {
      for (let j = 0; j < colWidth[i].length; j++) {
        if (result[j] < colWidth[i][j]) {
          result[j] = colWidth[i][j]
        }
      }
    }
    ws['!cols'] = result.map(w => ({ wch: w + 2 }))
  }
  const wb = utils.book_new()
  utils.book_append_sheet(wb, ws, 'Sheet1')
  const wbout = write(wb, { bookType: 'xlsx', type: 'array' })
  saveAs(new Blob([wbout], { type: 'application/octet-stream' }), `${filename}.xlsx`)
}

export { export_json_to_excel } 