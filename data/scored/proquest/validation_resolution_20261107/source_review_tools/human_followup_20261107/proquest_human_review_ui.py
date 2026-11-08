"""Human-operated review controls; run only in the authorized TDM notebook.

No model calls, automatic judgments, source exports, or paper edits. An assistant
may install/preview these controls but must never enter or attest human votes.
"""
import html
import json
import re
from datetime import datetime, timezone

from proquest_followup_tdm import Workspace, CHOICES, MODERN_FIELDS


LABELS = dict(decision='Is this an eligible economic forecast?',
    reason_category='Reason for the decision', topic='Economic topic',
    direction='Overall direction', price_direction='Price direction',
    unemployment_direction='Unemployment direction', horizon_months='Horizon in months',
    confidence='Confidence of the forecast', voice='Forecaster role', scope='Geographic scope',
    is_quoted_forecaster='Is a forecaster quoted?', current_state='Current economic conditions',
    process='Who resolved this disagreement?')
PROCESSES = [('One original reviewer resolves it','original_reviewer_adjudication'),
    ('Both original reviewers agree','both_humans_agree'),
    ('A third human adjudicates','third_human_adjudication')]


def human_answers(task, values, personally_reviewed):
    """Require an affirmative human action, while preserving unresolved fields."""
    from proquest_followup_tdm import validate_response
    if personally_reviewed is not True:
        raise ValueError('Read the source and affirm your own judgment before saving.')
    answer=dict(values)
    if task=='modern' and answer.get('decision')!='include':
        for field in MODERN_FIELDS:
            if field not in {'decision','reason_category'}:answer[field]=None
    if task=='adjudication' and answer.get('process')=='assistant_source_check':
        raise ValueError('Select the actual human adjudication process.')
    return validate_response(task,answer)


def completed_own_cases(workspace, task, reviewer):
    """Inspect only this human's records, never another reviewer's decisions."""
    completed=set()
    for file in workspace.events.glob(f'{task}_{reviewer}_*.json'):
        record=json.loads(file.read_text())
        if (record['reviewer']==reviewer and record['annotator_type']=='human'
                and record['task']==task):completed.add(record['audit_id'])
    return completed


def validated_human_protocol(value,reviewer):
    fields={'reviewer','task','prior_ai_label_exposure','exposure_basis','source_prose_included'}
    if set(value)!=fields or value['reviewer']!=reviewer:raise ValueError('Unexpected review protocol')
    if value['task'] not in {'modern','adjudication'}:raise ValueError('Unknown review task')
    if value['prior_ai_label_exposure'] not in {'concealed_operator_reported','exposed_operator_reported'}:
        raise ValueError('Declare actual prior label exposure')
    if value['exposure_basis']!='Reported by the person operating the human review form':
        raise ValueError('Unexpected protocol text')
    if value['source_prose_included'] is not False:raise ValueError('Do not export source prose')
    return dict(value)


class HumanReviewForm:
    def __init__(self, workspace, task):
        if task not in {'modern','adjudication'}:raise ValueError('Choose modern or adjudication')
        import ipywidgets as widgets
        from IPython.display import display
        self.widgets=widgets;self.display=display;self.template=workspace;self.task=task
        self.reader=None;self.reviewer=None;self.current=None
        self.identity=widgets.Text(description='Your identifier:',placeholder='Your name or study ID',
                                   style={'description_width':'140px'})
        self.exposure=widgets.Dropdown(description='Prior AI labels:',
            options=[('Choose your actual exposure',None),
                     ('I have not seen AI labels for these cases','concealed_operator_reported'),
                     ('I have seen AI labels, including on screen, for these cases','exposed_operator_reported')],
            value=None,style={'description_width':'140px'},layout=widgets.Layout(width='95%'))
        self.start=widgets.Button(description='Start my source review',button_style='info')
        self.progress=widgets.HTML();self.status=widgets.HTML();self.source=widgets.Output()
        fields=MODERN_FIELDS if task=='modern' else ['decision','reason_category','process']
        self.controls={}
        for field in fields:
            if field=='process':options=PROCESSES
            else:
                choices=sorted(CHOICES[field],key=lambda x:(type(x).__name__,str(x)))
                options=[(str(v).replace('_',' ').capitalize(),v) for v in choices]
            self.controls[field]=widgets.Dropdown(
                options=[('Choose / leave unresolved',None)]+options,value=None,
                description=LABELS[field],style={'description_width':'220px'},
                layout=widgets.Layout(width='95%'))
        self.attest=widgets.Checkbox(value=False,indent=False,
            description='I personally read the source and entered this judgment.')
        self.save=widgets.Button(description='Save my judgment and continue',button_style='success',disabled=True)
        self.export=widgets.Button(description='Export my completed category records',disabled=True)
        self.start.on_click(self._start);self.save.on_click(self._save);self.export.on_click(self._export)
        self.controls['decision'].observe(self._decision_changed,names='value')
        self.form=widgets.VBox(list(self.controls.values())+[self.attest,self.save,self.export])
        self.form.layout.display='none'
        self.container=widgets.VBox([widgets.HTML(
            '<b>Human source review</b><p>Enter only your own judgments. Do not consult another '
            'reviewer’s decisions during the modern review. An unresolved field may stay blank. '
            'A fall in the inflation rate does not by itself establish a fall in the price level. '
            'Choose joint agreement only after both reviewers have actually agreed. '
            'Original-reviewer adjudication is recorded separately from joint agreement and '
            'third-human adjudication. Source text stays in TDM; do not download this executed notebook.</p>'),
            self.identity,self.exposure,self.start,self.progress,self.status,self.source,self.form])

    def show(self):
        self.display(self.container)
        return self

    def _start(self, _):
        reviewer=self.identity.value.strip()
        if not re.fullmatch(r'[A-Za-z0-9_-]{1,50}',reviewer):
            self._message('Use 1–50 letters, digits, hyphens or underscores for your own identifier.')
            return
        if self.exposure.value is None:
            self._message('Record whether you have seen AI labels for these cases.');return
        # A separate directory prevents this form from reading another human's
        # votes or the assistant's recommendations, including during export.
        self.reader=Workspace(self.template.project,self.template.root)
        self.reader.events=self.template.events/('human_'+reviewer)
        self.reader.events.mkdir(exist_ok=True)
        protocol=self.reader.root/f'human_protocol_{reviewer}_{self.task}.json'
        description=dict(reviewer=reviewer,task=self.task,
            prior_ai_label_exposure=self.exposure.value,
            exposure_basis='Reported by the person operating the human review form',
            source_prose_included=False)
        if protocol.exists():
            if json.loads(protocol.read_text())!=description:
                self._message('The saved exposure declaration differs; use a new session identifier.');return
        else:
            with protocol.open('x') as stream:json.dump(description,stream,indent=2);stream.write('\n')
        self.reviewer=reviewer;self.identity.disabled=True;self.start.disabled=True
        self.exposure.disabled=True
        self.form.layout.display='';self._next()

    def _message(self, value):
        self.status.value='<p>'+html.escape(str(value))+'</p>'

    def _next(self):
        completed=completed_own_cases(self.reader,self.task,self.reviewer)
        cases=self.reader.tasks[self.task]
        self.progress.value=f'<b>{len(completed)} / {len(cases)} saved</b>'
        self.current=next((r for r in cases if r['audit_id'] not in completed),None)
        self.attest.value=False
        for control in self.controls.values():control.value=None
        self.save.disabled=self.current is None
        self.export.disabled=self.current is not None
        self.source.clear_output(wait=True)
        if self.current is None:
            self._message('Your fixed review set is complete. You may export category records.')
            return
        with self.source:
            from IPython.display import HTML
            source=self.reader._recover_claim(self.current['audit_id'])
            self.display(HTML('<h3>'+html.escape(source['date'])+'</h3><blockquote>'+
                html.escape(source['quote'])+'</blockquote><details><summary>Read full article</summary>'+
                '<pre style="white-space:pre-wrap;max-height:650px;overflow:auto">'+
                html.escape(source['article'])+'</pre></details>'))
            if self.task=='adjudication':
                self.display(HTML('<p>Original votes: reviewer 1 — '+
                    html.escape(self.current['reviewer1_decision'])+'; reviewer 2 — '+
                    html.escape(self.current['reviewer2_decision'])+'.</p>'))
        self._decision_changed(None)
        self._message('Read the source, then enter your judgment.')

    def _decision_changed(self, _):
        if self.task!='modern':return
        included=self.controls['decision'].value=='include'
        for field,control in self.controls.items():
            if field not in {'decision','reason_category'}:
                control.disabled=not included
                if not included:control.value=None

    def _save(self, _):
        try:
            answers=human_answers(self.task,{k:c.value for k,c in self.controls.items()},self.attest.value)
            self.reader.save(self.task,self.current['audit_id'],self.reviewer,answers,annotator_type='human')
        except (ValueError,FileExistsError) as error:
            self._message(error);return
        self._next()

    def _export(self, _):
        stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
        destination=self.reader.root/f'{self.task}_{self.reviewer}_{stamp}_categorical.json'
        receipt=self.reader.export_categorical(destination)
        value=json.loads(destination.read_text())
        tasks=sorted({e['task'] for e in value['events']})
        protocols=[validated_human_protocol(json.loads((self.reader.root/
            f'human_protocol_{self.reviewer}_{task}.json').read_text()),self.reviewer) for task in tasks]
        value.update(schema='proquest-followup-human-categorical-v2',human_review_protocols=protocols,
                     base_export_sha256=receipt['sha256'])
        bundle=destination.with_name(destination.stem+'_with_protocol.json')
        with bundle.open('x') as stream:json.dump(value,stream,indent=2);stream.write('\n')
        self._message(f'Saved {receipt["records"]} category records and your exposure declaration '
                      f'to {bundle.name}. No source prose is included.')
