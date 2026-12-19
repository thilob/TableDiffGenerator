# SPDX-License-Identifier: GPL-3.0-or-later
# Liefert die eingebetteten Stile und Browserfunktionen des HTML-Berichts.
# REPORT_CSS: Seitenaufbau, Inhaltsverzeichnis, kompakte Tabellenköpfe,
# Wertezeilen, Kommentarfeld mit rechtsbündiger Prüfmarkierung, schmale Bildschirme und Druckansicht.
# REPORT_JS: Funktionen nach Aufgabe und Ereignisbindung bei DOMContentLoaded.
# Tabellen und Pfadsuche: setAllDetails, openAndJump, filterToc, clearTocSearch.
# Exportauswahl: exportVisibleOnly, selectedExportStatuses, rowMatchesExport,
# validateExportStatuses.
# Druck und PDF: preparePrint, restoreAfterPrint, exportPdf.
# CSV: csvCell, cellText, exportCsv.
# Filterauswahl: statusMatchesFilter, setFilterButtonState, toggleFilter.
# Zeilen, Tabellen und Baumansicht: applyStatusesToTable, refreshFilters,
# filterTable, filterAllTables.
# Prüfvermerke: reviewDownloadName, setupReviewNotes.
# Lokale Funktionen in setupReviewNotes: warnBeforeLeaving, updateWarning,
# markSaved.

from __future__ import annotations

REPORT_CSS = """
:root{
    --sapBackgroundColor:#f5f6f7;
    --sapShellColor:#354a5f;
    --sapShell_TextColor:#fff;
    --sapPageHeader_Background:#fff;
    --sapObjectHeader_Background:#fff;
    --sapGroup_ContentBackground:#fff;
    --sapList_HeaderBackground:#f7f7f7;
    --sapList_BorderColor:#d9d9d9;
    --sapList_TableGroupHeaderBackground:#f2f2f2;
    --sapTextColor:#1d2d3e;
    --sapContent_LabelColor:#556b82;
    --sapLinkColor:#0a6ed1;
    --sapButton_BorderColor:#0a6ed1;
    --sapButton_TextColor:#0a6ed1;
    --sapButton_Hover_Background:#ebf5fe;
    --sapHighlightColor:#0854a0;
    --sapInformationBackground:#e5f2ff;
    --sapSuccessBackground:#f1fdf6;
    --sapSuccessBorderColor:#188918;
    --sapWarningBackground:#fff8d6;
    --sapWarningBorderColor:#e76500;
    --sapErrorBackground:#ffb8b8;
    --sapErrorBorderColor:#bb0000;
    --sapContent_Shadow0:0 0 0 1px rgba(0,0,0,.08),0 2px 8px rgba(0,0,0,.08);
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{
    margin:0;
    background:var(--sapBackgroundColor);
    color:var(--sapTextColor);
    font-family:"72","72full",Arial,Helvetica,sans-serif;
    font-size:14px;
    line-height:1.4;
}
a{color:var(--sapLinkColor);text-decoration:none}
a:hover{text-decoration:underline}
.ui5-shellbar{
    position:sticky;
    top:0;
    z-index:10;
    display:flex;
    align-items:center;
    min-height:48px;
    padding:0 24px;
    background:var(--sapShellColor);
    color:var(--sapShell_TextColor);
    box-shadow:0 2px 4px rgba(0,0,0,.18);
}
.ui5-product-switch{font-size:18px;margin-right:12px}
.ui5-shell-title{font-size:16px;font-weight:700}
.ui5-shell-subtitle{margin-left:12px;color:#d3dce6;font-size:13px}
.ui5-page{max-width:1440px;margin:0 auto;padding:24px}
.ui5-object-page-header{
    background:var(--sapObjectHeader_Background);
    border-bottom:1px solid var(--sapList_BorderColor);
    box-shadow:var(--sapContent_Shadow0);
    padding:20px 24px;
}
h1{margin:0;color:var(--sapTextColor);font-size:26px;font-weight:400;letter-spacing:0}
.ui5-title-row{display:flex;align-items:flex-start;justify-content:space-between;gap:16px;flex-wrap:wrap}
.ui5-subtitle{margin:6px 0 0;color:var(--sapContent_LabelColor);font-size:14px}
.ui5-kpis{display:flex;gap:12px;flex-wrap:wrap;margin-top:18px}
.ui5-kpi{
    min-width:132px;
    padding:10px 12px;
    background:#f7f7f7;
    border:1px solid var(--sapList_BorderColor);
    border-radius:4px;
}
.ui5-kpi-value{display:block;font-size:22px;font-weight:700;color:var(--sapHighlightColor)}
.ui5-kpi-label{display:block;margin-top:2px;color:var(--sapContent_LabelColor);font-size:12px}
.ui5-section{margin-top:16px}
.ui5-panel{
    background:var(--sapGroup_ContentBackground);
    border:1px solid var(--sapList_BorderColor);
    border-radius:4px;
    box-shadow:0 1px 2px rgba(0,0,0,.04);
}
.ui5-panel-header{
    display:flex;
    align-items:center;
    justify-content:space-between;
    gap:16px;
    min-height:44px;
    padding:0 16px;
    background:var(--sapList_HeaderBackground);
    border-bottom:1px solid var(--sapList_BorderColor);
}
.ui5-panel-title{font-size:16px;font-weight:700}
.ui5-toolbar{display:flex;align-items:center;gap:8px;flex-wrap:wrap;padding:12px 16px}
.ui5-button{
    min-height:32px;
    border:1px solid var(--sapButton_BorderColor);
    border-radius:4px;
    background:#fff;
    color:var(--sapButton_TextColor);
    padding:6px 12px;
    font:inherit;
    font-weight:700;
    cursor:pointer;
}
.ui5-button:hover{background:var(--sapButton_Hover_Background)}
.ui5-button:focus-visible,.ui5-input:focus-visible{outline:2px solid var(--sapHighlightColor);outline-offset:1px}
.ui5-checkbox{display:inline-flex;align-items:center;gap:6px;min-height:32px;color:var(--sapContent_LabelColor);font-weight:700;cursor:pointer}
.ui5-checkbox input{width:16px;height:16px;margin:0;accent-color:var(--sapHighlightColor)}
.global-filters{display:flex;align-items:center;gap:8px;flex:1 1 100%;flex-wrap:wrap;padding-top:8px;border-top:1px solid var(--sapList_BorderColor)}
.global-filter-title{color:var(--sapTextColor);font-weight:700}
.export-filters{display:flex;align-items:center;gap:12px;flex:1 1 100%;flex-wrap:wrap;padding-top:8px;border-top:1px solid var(--sapList_BorderColor)}
.export-filter-title{color:var(--sapTextColor);font-weight:700}
.ui5-button-icon{padding:5px 10px}
.ui5-input{
    min-height:32px;
    width:min(420px,100%);
    border:1px solid #89919a;
    border-radius:4px;
    background:#fff;
    color:var(--sapTextColor);
    padding:6px 10px;
    font:inherit;
}
.ui5-meta-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px;padding:16px}
.ui5-label{color:var(--sapContent_LabelColor);font-size:12px}
.ui5-token-list{display:flex;gap:8px;flex-wrap:wrap;margin-top:6px}
.ui5-token{
    display:inline-flex;
    align-items:center;
    min-height:26px;
    max-width:100%;
    border:1px solid #b3d4f5;
    border-radius:4px;
    background:var(--sapInformationBackground);
    color:#174a7c;
    padding:3px 8px;
    overflow-wrap:anywhere;
}
.toc-details{overflow:hidden}
.toc-details>summary,.codeplug-table>summary{
    display:flex;
    align-items:center;
    gap:6px;
    padding:6px 12px;
    background:var(--sapList_HeaderBackground);
    border-bottom:1px solid var(--sapList_BorderColor);
    cursor:pointer;
    font-weight:700;
    list-style:none;
}
.toc-details>summary::-webkit-details-marker,.codeplug-table>summary::-webkit-details-marker{display:none}
.toc-details>summary::before,.codeplug-table>summary::before{content:"\\25B8";color:var(--sapContent_LabelColor);margin-right:2px}
.toc-details[open]>summary::before,.codeplug-table[open]>summary::before{content:"\\25BE"}
.codeplug-table>summary{
    display:grid;
    grid-template-columns:auto minmax(0,1fr) auto;
    gap:2px 6px;
    padding:1px 10px 2px;
    line-height:1.2;
}
.summary-title{grid-column:2/-1;overflow-wrap:anywhere}
.summary-metrics{grid-column:2;display:flex;align-items:center;gap:4px;flex-wrap:wrap}
.summary-label{
    display:inline-flex;
    align-items:center;
    min-height:24px;
    border-radius:4px;
    padding:2px 8px;
    font-size:12px;
    font-weight:700;
    white-space:nowrap;
    cursor:pointer;
    font-family:inherit;
}
.summary-metrics .summary-label{min-height:20px;padding:1px 6px}
.summary-label-same{background:var(--sapSuccessBackground);border:1px solid var(--sapSuccessBorderColor);color:#107e3e}
.summary-label-different{background:var(--sapWarningBackground);border:1px solid var(--sapWarningBorderColor);color:#8a4100}
.summary-label-missing{background:#ffcaca;border:1px solid var(--sapErrorBorderColor);color:#8f0000}
.summary-label-diff{background:var(--sapInformationBackground);border:1px solid var(--sapHighlightColor);color:#174a7c}
.summary-label-active{box-shadow:0 0 0 2px var(--sapHighlightColor)}
.top-link{
    border:1px solid transparent;
    border-radius:4px;
    padding:1px 6px;
    font-size:12px;
    font-weight:700;
}
.top-link:hover{background:var(--sapButton_Hover_Background);text-decoration:none}
.toc-search{display:flex;gap:6px;flex-wrap:wrap;padding:6px 12px;border-bottom:1px solid var(--sapList_BorderColor)}
.toc,.toc ul{margin:0;padding:0;list-style:none}
.toc{padding:4px 10px;overflow:auto}
.toc ul{margin-left:10px;padding-left:10px;border-left:1px solid var(--sapList_BorderColor)}
.toc summary,.toc a{padding:2px 4px;overflow-wrap:anywhere}
.toc summary{cursor:pointer;font-weight:700}
.toc a{display:block}
.toc summary:hover,.toc a:hover{background:#f0f7ff;text-decoration:none}
.toc-empty{display:none;margin:0;padding:14px 16px;color:var(--sapContent_LabelColor)}
.codeplug-table{margin-top:5px;overflow:hidden;scroll-margin-top:54px}
.table-wrap{overflow:auto;background:#fff}
table{width:100%;border-collapse:collapse;background:#fff;table-layout:auto}
th,td{
    border-bottom:1px solid var(--sapList_BorderColor);
    border-right:1px solid var(--sapList_BorderColor);
    padding:8px 10px;
    text-align:left;
    vertical-align:top;
    overflow-wrap:anywhere;
}
th:last-child,td:last-child{border-right:0}
th{
    padding:3px 10px;
    background:var(--sapList_TableGroupHeaderBackground);
    color:var(--sapContent_LabelColor);
    font-weight:700;
}
td:first-child{font-weight:700;background:#fafafa}
.same{background:var(--sapSuccessBackground);box-shadow:inset 4px 0 0 var(--sapSuccessBorderColor)}
.different{background:var(--sapWarningBackground);box-shadow:inset 4px 0 0 var(--sapWarningBorderColor)}
.missing{background:var(--sapErrorBackground);box-shadow:inset 4px 0 0 var(--sapErrorBorderColor)}
.empty{color:var(--sapContent_LabelColor)}
.review-cell{min-width:12rem;padding-block:2px}
@media screen{
    .review-cell{width:32%;min-width:clamp(14rem,25vw,20rem)}
}
.parameter-badge{display:inline-block;padding:2px 6px;border-radius:4px;font-weight:700}
.parameter-badge.parameter-match{color:#14532d;background:#dcfce7}
.parameter-badge.parameter-mismatch{color:#8b1a1a;background:#fee2e2}
td.parameter-mismatch{outline:2px solid #b42318;outline-offset:-2px}
.parameter-cell code{white-space:pre-wrap;overflow-wrap:anywhere}
.review-fields{display:flex;flex-direction:column;align-items:flex-end;gap:2px}
.review-comment.ui5-input{width:100%;min-height:26px;padding:2px 6px;resize:vertical}
.review-cell label,.review-filter-label{display:inline-flex;align-items:center;gap:4px}
.review-fields label{white-space:nowrap}
#review-toolbar{margin-top:12px}
#review-status:empty{display:none}
@media (max-width:700px){
    .ui5-shellbar{padding:0 16px}
    .ui5-shell-subtitle{display:none}
    .ui5-page{padding:12px}
    .ui5-object-page-header{padding:16px}
    h1{font-size:22px}
    .ui5-toolbar,.toc-search{align-items:stretch}
    .ui5-button,.ui5-input{width:100%}
    .summary-metrics{grid-column:1/3;min-width:0}
    .summary-metrics .summary-label{max-width:100%;white-space:normal;overflow-wrap:anywhere}
    .top-link{white-space:nowrap}
}
@media print{
    @page{size:auto;margin:12mm}
    html{scroll-behavior:auto}
    body{background:#fff;font-size:10pt;-webkit-print-color-adjust:exact;print-color-adjust:exact}
    .ui5-shellbar,.ui5-toolbar,.toc-panel,.top-link{display:none!important}
    .ui5-page{max-width:none;margin:0;padding:0}
    .ui5-object-page-header,.ui5-panel{box-shadow:none}
    .ui5-object-page-header{padding:0 0 10mm;border:0}
    .ui5-section{margin-top:6mm}
    .codeplug-table{overflow:visible;break-before:auto}
    .codeplug-table>summary{break-after:avoid}
    .table-wrap{overflow:visible}
    table{font-size:9pt}
    thead{display:table-header-group}
    tr{break-inside:avoid}
    th,td{padding:4px 6px}
}
"""


REPORT_JS = """
function setAllDetails(open){
    document.querySelectorAll('details.codeplug-table').forEach(function(item){item.open=open;});
}
function openAndJump(id){
    var item=document.getElementById(id);
    if(item){item.open=true;item.scrollIntoView({behavior:'smooth',block:'start'});}
}
function filterToc(){
    var term=document.getElementById('toc-search').value.trim().toLowerCase();
    var shown=0;
    var tree=document.getElementById('toc-list');
    tree.querySelectorAll('details').forEach(function(branch){
        if(term && !branch.hasAttribute('data-was-open')){
            branch.dataset.wasOpen=String(branch.open);
        }else if(!term && branch.hasAttribute('data-was-open')){
            branch.open=branch.dataset.wasOpen==='true';
            delete branch.dataset.wasOpen;
        }
        branch.parentElement.hidden=true;
    });
    tree.querySelectorAll('[data-jump]').forEach(function(link){
        var table=document.getElementById(link.dataset.jump);
        var match=table.style.display!=='none' && (!term ||
            table.querySelector('.summary-title').textContent.toLowerCase().includes(term));
        link.parentElement.hidden=!match;
        if(!match){return;}
        shown++;
        var branch=link.closest('details');
        while(branch && tree.contains(branch) && branch.parentElement.hidden){
            branch.parentElement.hidden=false;
            if(term){branch.open=true;}
            branch=branch.parentElement.closest('details');
        }
    });
    document.getElementById('toc-empty').style.display=shown?'none':'block';
}
function clearTocSearch(){
    document.getElementById('toc-search').value='';
    filterToc();
    document.getElementById('toc-search').focus();
}
function exportVisibleOnly(){
    var option=document.getElementById('export-visible-only');
    return option&&option.checked;
}
function selectedExportStatuses(){
    return Array.from(document.querySelectorAll('.export-status-filter:checked')).map(function(option){
        return option.value;
    });
}
function rowMatchesExport(row,statuses){
    return statuses.some(function(filterStatus){
        return statusMatchesFilter(row.dataset.status,filterStatus);
    });
}
function validateExportStatuses(){
    var statuses=selectedExportStatuses();
    if(statuses.length===0){
        window.alert('Bitte mindestens einen Exportfilter auswählen.');
        return null;
    }
    return statuses;
}
var printState=null;
function preparePrint(statuses){
    if(printState){return true;}
    statuses=statuses||selectedExportStatuses();
    if(statuses.length===0){return false;}
    var details=Array.from(document.querySelectorAll('details.codeplug-table'));
    var rows=Array.from(document.querySelectorAll('details.codeplug-table tbody tr'));
    printState={
        detailsOpen:details.map(function(item){return item.open;}),
        detailsDisplay:details.map(function(item){return item.style.display;}),
        rowDisplay:rows.map(function(row){return row.style.display;})
    };
    var visibleOnly=exportVisibleOnly();
    rows.forEach(function(row,index){
        var visibleInTable=!visibleOnly||printState.rowDisplay[index]!=='none';
        row.style.display=rowMatchesExport(row,statuses)&&visibleInTable?'':'none';
    });
    details.forEach(function(item){
        item.open=true;
        var hasVisibleRow=Array.from(item.querySelectorAll('tbody tr')).some(function(row){
            return row.style.display!=='none';
        });
        item.style.display=hasVisibleRow?'':'none';
    });
    return true;
}
function restoreAfterPrint(){
    if(!printState){return;}
    var details=Array.from(document.querySelectorAll('details.codeplug-table'));
    var rows=Array.from(document.querySelectorAll('details.codeplug-table tbody tr'));
    details.forEach(function(item,index){
        item.open=printState.detailsOpen[index];
        item.style.display=printState.detailsDisplay[index];
    });
    rows.forEach(function(row,index){row.style.display=printState.rowDisplay[index];});
    printState=null;
}
function exportPdf(){
    var statuses=validateExportStatuses();
    if(!statuses||!preparePrint(statuses)){return;}
    window.print();
}
function csvCell(value){
    var text=String(value);
    if(/^[=+@-]/.test(text)){text="'"+text;}
    return '"'+text.replace(/"/g,'""')+'"';
}
function cellText(cell){
    return cell.textContent.replace(/\\u00a0/g,' ').trim();
}
function exportCsv(){
    var statuses=validateExportStatuses();
    if(!statuses){return;}
    var fileNames=Array.from(document.querySelectorAll('.input-file-token')).map(function(token){
        return token.dataset.fileName;
    });
    var csvRows=[['Tabelle','Parameter','Status'].concat(fileNames)];
    document.querySelectorAll('details.codeplug-table').forEach(function(tablePanel){
        var title=cellText(tablePanel.querySelector('.summary-title'));
        tablePanel.querySelectorAll('tbody tr').forEach(function(row){
            if(!rowMatchesExport(row,statuses)){return;}
            if(exportVisibleOnly()&&row.style.display==='none'){return;}
            var cells=Array.from(row.querySelectorAll('td:not(.review-cell):not(.parameter-cell)')).map(cellText);
            csvRows.push([title,cells[0],row.dataset.status].concat(cells.slice(1)));
        });
    });
    var csv='\\uFEFF'+csvRows.map(function(row){return row.map(csvCell).join(';');}).join('\\r\\n');
    var blob=new Blob([csv],{type:'text/csv;charset=utf-8'});
    var url=URL.createObjectURL(blob);
    var link=document.createElement('a');
    link.href=url;
    link.download='tablediffgenerator-vergleich.csv';
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.setTimeout(function(){URL.revokeObjectURL(url);},0);
}
function statusMatchesFilter(rowStatus,filterStatus){
    return rowStatus===filterStatus||
        (filterStatus==='diff'&&(rowStatus==='different'||rowStatus==='missing'));
}
function setFilterButtonState(button,isActive){
    button.classList.toggle('summary-label-active',isActive);
    button.setAttribute('aria-pressed',isActive?'true':'false');
}
function toggleFilter(button){
    const active=button.getAttribute('aria-pressed')!=='true';
    setFilterButtonState(button,active);
    if(active&&(button.dataset.status==='diff'||button.id==='parameter-filter')){
        setAllDetails(true);
    }
}
function applyStatusesToTable(table,hideEmpty){
    let hasVisibleRow=false;
    const activeStatuses=Array.from(table.querySelectorAll('.summary-label-active'), function(label){
        return label.dataset.status;
    });
    const reviewFilter=document.getElementById('review-filter').value;
    const parameterActive=document.getElementById('parameter-filter')?.getAttribute('aria-pressed')==='true';
    const includeDiff=activeStatuses.includes('diff');
    table.querySelectorAll('tbody tr').forEach(function(row){
        const matchesStatus=activeStatuses.length===0||activeStatuses.some(function(filterStatus){
            return statusMatchesFilter(row.dataset.status,filterStatus);
        });
        const checked=row.querySelector('.review-checked');
        const matchesReview=reviewFilter==='all' ||
            (checked && checked.checked===(reviewFilter==='checked'));
        let matches=matchesStatus;
        if(parameterActive){
            const hasParameter=row.dataset.parameter==='true';
            matches=includeDiff ? matchesStatus||hasParameter : matchesStatus&&hasParameter;
        }
        // Die Hinweiszeile „Tabelle fehlt oder leer“ hat keinen Prüfvermerk.
        const visible=matches && matchesReview && (!hideEmpty || !!checked);
        row.style.display=visible?'':'none';
        if(visible){hasVisibleRow=true;}
    });
    const display=hideEmpty && !hasVisibleRow?'none':'';
    if(table.style.display===display){return false;}
    table.style.display=display;
    return true;
}
function refreshFilters(tables=document.querySelectorAll('.codeplug-table')){
    const hideEmpty=document.getElementById('hide-empty-tables').checked;
    let changed=false;
    tables.forEach(function(table){
        if(applyStatusesToTable(table,hideEmpty)){changed=true;}
    });
    if(changed){
        filterToc();
        document.getElementById('no-visible-tables').hidden=Array.from(
            document.querySelectorAll('.codeplug-table')
        ).some(function(table){return table.style.display!=='none';});
    }
}
function filterTable(id,trigger){
    var table=document.getElementById(id);
    if(!table||!trigger){return;}
    toggleFilter(trigger);
    table.open=true;
    refreshFilters([table]);
}
function filterAllTables(trigger){
    if(!trigger){return;}
    toggleFilter(trigger);
    var activeStatuses=Array.from(document.querySelectorAll('.global-filter-button.summary-label-active')).map(function(button){
        return button.dataset.status;
    });
    document.querySelectorAll('details.codeplug-table').forEach(function(table){
        table.querySelectorAll('.summary-label').forEach(function(button){
            setFilterButtonState(button,activeStatuses.indexOf(button.dataset.status)!==-1);
        });
    });
    refreshFilters();
}
function reviewDownloadName(){
    const urlName=window.location.pathname.split('/').pop();
    let reportName=urlName;
    try{
        reportName=decodeURIComponent(urlName);
    }catch(error){
        if(!(error instanceof URIError)){throw error;}
    }
    return /.+[.]html?$/i.test(reportName)
        ? reportName.replace(/[.]html?$/i, '.json')
        : 'pruefvermerke.json';
}
function setupReviewNotes(){
    const comparisonId=document.getElementById('review-toolbar').dataset.comparisonId;
    const status=document.getElementById('review-status');
    const fileInput=document.getElementById('review-file');
    const reviewFilter=document.getElementById('review-filter');
    const unsaved=document.getElementById('review-unsaved');
    const rows=new Map();
    const dirtyRows=new Set();
    let savedNotes=new Map();
    document.querySelectorAll('[data-review-id]').forEach(function(row){
        rows.set(row.dataset.reviewId, {
            comment:row.querySelector('.review-comment'),
            checked:row.querySelector('.review-checked')
        });
    });
    function warnBeforeLeaving(event){
        event.preventDefault();
        event.returnValue=true;
    }
    function updateWarning(){
        unsaved.hidden=dirtyRows.size===0;
        if(unsaved.hidden){
            window.removeEventListener('beforeunload', warnBeforeLeaving);
        }else{
            window.addEventListener('beforeunload', warnBeforeLeaving);
        }
    }
    function markSaved(notes){
        savedNotes=notes;
        dirtyRows.clear();
        updateWarning();
    }
    document.querySelector('main').addEventListener('input', function(event){
        if(!event.target.matches('.review-comment, .review-checked')){return;}
        const id=event.target.closest('[data-review-id]').dataset.reviewId;
        const fields=rows.get(id);
        const saved=savedNotes.get(id);
        if(fields.comment.value===(saved?.comment ?? '') &&
            fields.checked.checked===(saved?.checked ?? false)){
            dirtyRows.delete(id);
        }else{
            dirtyRows.add(id);
        }
        updateWarning();
    });
    reviewFilter.addEventListener('change', function(){refreshFilters();});
    document.querySelector('main').addEventListener('change', function(event){
        if(reviewFilter.value!=='all' && event.target.matches('.review-checked')){
            refreshFilters([event.target.closest('.codeplug-table')]);
        }
    });
    document.getElementById('review-export').addEventListener('click', function(){
        const notes=[];
        rows.forEach(function(fields,id){
            if(fields.comment.value || fields.checked.checked){
                notes.push({id:id, comment:fields.comment.value, checked:fields.checked.checked});
            }
        });
        const data=JSON.stringify({version:1, comparisonId:comparisonId, notes:notes}, null, 2);
        const url=URL.createObjectURL(new Blob([data], {type:'application/json'}));
        const link=document.createElement('a');
        link.href=url;
        link.download=reviewDownloadName();
        link.click();
        markSaved(new Map(notes.map(function(note){return [note.id,note];})));
        setTimeout(function(){URL.revokeObjectURL(url);}, 1000);
    });
    document.getElementById('review-import').addEventListener('click', function(){
        fileInput.click();
    });
    fileInput.addEventListener('change', async function(){
        const file=fileInput.files[0];
        fileInput.value='';
        if(!file){return;}
        // A JSON escape can use six bytes per comment character.
        const maxFileSize=1024+rows.size*(256*6+256);
        if(file.size>maxFileSize){
            status.textContent='Die Datei mit den Prüfvermerken ist zu groß.';
            return;
        }

        const notes=new Map();
        try{
            const data=JSON.parse(await file.text());
            if(!data || data.version!==1 || !Array.isArray(data.notes)){
                throw new Error('Das Dateiformat der Prüfvermerke ist ungültig.');
            }
            if(data.comparisonId!==comparisonId){
                throw new Error('Die Prüfvermerke gehören zu einem anderen Vergleich.');
            }
            for(const note of data.notes){
                if(!note || !rows.has(note.id) || notes.has(note.id) ||
                    typeof note.comment!=='string' || note.comment.length>256 ||
                    typeof note.checked!=='boolean'){
                    throw new Error('Die Datei enthält ungültige Prüfvermerke.');
                }
                notes.set(note.id,note);
            }
        }catch(error){
            status.textContent=error instanceof SyntaxError
                ? 'Die Datei enthält kein gültiges JSON.'
                : error.message;
            return;
        }
        rows.forEach(function(fields,id){
            const note=notes.get(id);
            fields.comment.value=note ? note.comment : '';
            fields.checked.checked=note ? note.checked : false;
        });
        markSaved(notes);
        refreshFilters();
        status.textContent='Prüfvermerke geladen.';
    });
}
document.addEventListener('DOMContentLoaded', function(){
    setupReviewNotes();
    const hideEmpty=document.getElementById('hide-empty-tables');
    hideEmpty.addEventListener('change', function(){refreshFilters();});
    if(hideEmpty.checked){refreshFilters();}
    document.querySelectorAll('[data-action="open-all"]').forEach(function(button){
        button.addEventListener('click', function(){setAllDetails(true);});
    });
    document.querySelectorAll('[data-action="close-all"]').forEach(function(button){
        button.addEventListener('click', function(){setAllDetails(false);});
    });
    document.querySelectorAll('[data-action="export-pdf"]').forEach(function(button){
        button.addEventListener('click', exportPdf);
    });
    document.querySelectorAll('[data-action="export-csv"]').forEach(function(button){
        button.addEventListener('click', exportCsv);
    });
    document.querySelectorAll('[data-action="clear-toc-search"]').forEach(function(button){
        button.addEventListener('click', clearTocSearch);
    });
    document.querySelectorAll('[data-toc-open]').forEach(function(button){
        button.addEventListener('click', function(){
            document.querySelectorAll('#toc-list details').forEach(function(branch){
                branch.open=button.dataset.tocOpen==='true';
            });
        });
    });
    var tocSearch=document.getElementById('toc-search');
    if(tocSearch){tocSearch.addEventListener('input', filterToc);}
    document.querySelectorAll('[data-jump]').forEach(function(link){
        link.addEventListener('click', function(event){
            event.preventDefault();
            openAndJump(link.dataset.jump);
        });
    });
    document.querySelectorAll('.global-filter-button').forEach(function(button){
        button.addEventListener('click', function(){filterAllTables(button);});
    });
    const parameterFilter=document.getElementById('parameter-filter');
    if(parameterFilter){
        parameterFilter.addEventListener('click', function(){
            toggleFilter(parameterFilter);
            refreshFilters();
        });
    }
    document.querySelectorAll('.codeplug-table .summary-label').forEach(function(button){
        button.addEventListener('click', function(event){
            event.stopPropagation();
            filterTable(button.dataset.tableId, button);
        });
    });
    document.querySelectorAll('.top-link').forEach(function(link){
        link.addEventListener('click', function(event){event.stopPropagation();});
    });
    window.addEventListener('beforeprint', function(){preparePrint();});
    window.addEventListener('afterprint', restoreAfterPrint);
});
"""
