
import { jsPDF } from 'jspdf'

const PAGE_COUNTS = {
  short: 10,
  medium: 16,
  long: 26,
}

function addWrappedText(doc, text, x, y, maxWidth, fontSize = 10) {
  doc.setFontSize(fontSize)

  const lines = doc.splitTextToSize(
    String(text || 'Not provided'),
    maxWidth
  )

  doc.text(lines, x, y)

  return y + lines.length * (fontSize * 0.5)
}

export function downloadChapterPdf(request) {
  const doc = new jsPDF('p', 'mm', 'a4')

  const pageWidth = doc.internal.pageSize.getWidth()
  const pageHeight = doc.internal.pageSize.getHeight()
  const margin = 18

  const title = request.chapterTitle || 'Untitled Chapter'
  const storyTitle = request.storyTitle || request.story?.title || 'HOSHIKAI Story'
  const totalPages = PAGE_COUNTS[request.length] || 10

  // Cover page
  doc.setFontSize(26)
  doc.text('HOSHIKAI', pageWidth / 2, 65, { align: 'center' })

  doc.setFontSize(19)
  doc.text(title, pageWidth / 2, 95, {
    align: 'center',
    maxWidth: pageWidth - 40,
  })

  doc.setFontSize(12)
  doc.text(storyTitle, pageWidth / 2, 110, { align: 'center' })

  doc.setFontSize(10)
  doc.text('AI Comic Chapter Preview', pageWidth / 2, 135, {
    align: 'center',
  })

  // Chapter details page
  doc.addPage()

  let y = 25

  doc.setFontSize(18)
  doc.text('Chapter Details', margin, y)
  y += 15

  doc.setFontSize(11)
  y = addWrappedText(doc, `Chapter: ${title}`, margin, y, pageWidth - 36)
  y += 5

  y = addWrappedText(
    doc,
    `Story: ${storyTitle}`,
    margin,
    y,
    pageWidth - 36
  )
  y += 5

  y = addWrappedText(
    doc,
    `Chapter Number: ${request.chapterNumber || 1}`,
    margin,
    y,
    pageWidth - 36
  )
  y += 5

  y = addWrappedText(
    doc,
    `Length: ${request.length || 'short'}`,
    margin,
    y,
    pageWidth - 36
  )
  y += 12

  doc.setFontSize(14)
  doc.text('Chapter Instructions', margin, y)
  y += 9

  doc.setFontSize(10)
  y = addWrappedText(
    doc,
    request.instructions,
    margin,
    y,
    pageWidth - 36
  )
  y += 10

  doc.setFontSize(14)
  doc.text('Key Events', margin, y)
  y += 9

  doc.setFontSize(10)
  y = addWrappedText(
    doc,
    request.keyEvents,
    margin,
    y,
    pageWidth - 36
  )

  // Manga preview pages
  for (let page = 1; page <= totalPages; page++) {
    doc.addPage()

    doc.setFontSize(16)
    doc.text(title, margin, 18)

    doc.setFontSize(10)
    doc.text(`PAGE ${page}`, pageWidth - margin, 18, {
      align: 'right',
    })

    const panelTop = 32
    const panelGap = 8
    const panelWidth = (pageWidth - margin * 2 - panelGap) / 2
    const panelHeight = 95

    const panels = [
      'Opening Scene',
      'Story Development',
      'Character Moment',
      'Final Scene',
    ]

    panels.forEach((panel, index) => {
      const column = index % 2
      const row = Math.floor(index / 2)

      const x = margin + column * (panelWidth + panelGap)
      const panelY = panelTop + row * (panelHeight + panelGap)

      doc.setDrawColor(130, 130, 150)
      doc.rect(x, panelY, panelWidth, panelHeight)

      doc.setFontSize(11)
      doc.text(panel, x + 5, panelY + 12)

      doc.setFontSize(9)
      doc.text(
        'Artwork placeholder',
        x + panelWidth / 2,
        panelY + panelHeight / 2,
        { align: 'center' }
      )
    })
  }

  // Footer numbering: no page variable from the previous loops
  const actualPageCount = doc.internal.getNumberOfPages()

  for (let pageNumber = 2; pageNumber <= actualPageCount; pageNumber++) {
    doc.setPage(pageNumber)
    doc.setFontSize(9)

    doc.text(
      `${pageNumber - 1} / ${actualPageCount - 1}`,
      pageWidth / 2,
      pageHeight - 8,
      { align: 'center' }
    )
  }

  const safeTitle = title.replace(/[^a-z0-9]/gi, '_')

  doc.save(`HOSHIKAI_${safeTitle}.pdf`)
}


