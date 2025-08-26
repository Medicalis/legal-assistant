import { useState } from 'react'
import axios from 'axios'

export default function App(){
  const [q, setQ] = useState('')
  const [ans, setAns] = useState(null)
  const [loading, setLoading] = useState(false)

  const ask = async () =>{
    if(!q) return
    setLoading(true)
    try{
      const res = await axios.post('http://localhost:8000/ask', {question: q})
      setAns(res.data)
    }catch(e){
      setAns({answer: 'Erreur: ' + (e.response?.data?.detail || e.message)})
    }
    setLoading(false)
  }

  return (
    <div style={{padding:20, fontFamily:'Arial, sans-serif'}}>
      <h1>Assistant Juridique & Fiscal (MVP)</h1>
      <div>
        <input value={q} onChange={e=>setQ(e.target.value)} placeholder='Posez une question...' style={{width:'60%', padding:8}}/>
        <button onClick={ask} style={{marginLeft:8, padding:'8px 12px'}}>Poser</button>
      </div>
      {loading && <p>Chargement...</p>}
      {ans && (
        <div style={{marginTop:20, border:'1px solid #ddd', padding:12}}>
          <h3>Réponse</h3>
          <pre style={{whiteSpace:'pre-wrap'}}>{ans.answer}</pre>
          {ans.sources && ans.sources.length>0 && (
            <div>
              <h4>Sources</h4>
              <ul>
                {ans.sources.map((s,i)=>(<li key={i}>{s.meta?.source || s.meta?.source || 'source'}</li>))}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
