from ..seed.data import ACTIVITIES
from .. import database

async def list_activities(subject=None,difficulty=None,skip=0,limit=24):
    if database.db is None:
        rows=ACTIVITIES
        if subject: rows=[x for x in rows if x['subject'].lower()==subject.lower()]
        if difficulty: rows=[x for x in rows if x['difficulty'].lower()==difficulty.lower()]
        return rows[skip:skip+limit],len(rows)
    query={}
    if subject:query['subject']={'$regex':f'^{subject}$','$options':'i'}
    if difficulty:query['difficulty']=difficulty
    total=await database.db.activities.count_documents(query)
    rows=await database.db.activities.find(query,{'_id':0}).skip(skip).limit(limit).to_list(limit)
    return rows,total

async def get_activity(slug):
    if database.db is None:return next((x for x in ACTIVITIES if x['slug']==slug),None)
    return await database.db.activities.find_one({'slug':slug},{'_id':0})

async def search_local(q,subject=None,difficulty=None,skip=0,limit=24):
    terms=q.lower().split()
    if database.db is not None:
        query={'$text':{'$search':q}}
        if subject:query['subject']={'$regex':f'^{subject}$','$options':'i'}
        if difficulty:query['difficulty']=difficulty
        total=await database.db.activities.count_documents(query)
        rows=await database.db.activities.find(query,{'_id':0,'score':{'$meta':'textScore'}}).sort([('score',{'$meta':'textScore'})]).skip(skip).limit(limit).to_list(limit)
        return rows,total
    rows=[]
    for a in ACTIVITIES:
        hay=' '.join([a['title'],a['topic'],a['description'],' '.join(a['tags'])]).lower()
        score=sum(1 for t in terms if t in hay)
        if score and (not subject or a['subject'].lower()==subject.lower()) and (not difficulty or a['difficulty'].lower()==difficulty.lower()):rows.append((score,a))
    rows.sort(key=lambda x:x[0],reverse=True)
    return [x[1] for x in rows[skip:skip+limit]],len(rows)
