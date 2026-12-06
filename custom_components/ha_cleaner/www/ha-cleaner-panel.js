class HACleanerPanel extends HTMLElement {
  set hass(hass) { this._hass=hass; this.render(); }
  getData() {
    const states=Object.values(this._hass?.states||{});
    const sensor=states.find(x=>x.entity_id.startsWith("sensor.") && Array.isArray(x.attributes?.entities) && x.attributes.entities.some(e=>e.entity_id?.startsWith("sensor.") || e.entity_id?.startsWith("binary_sensor.")));
    const auto=states.find(x=>x.entity_id.startsWith("sensor.") && Array.isArray(x.attributes?.entities) && x.attributes.entities.some(e=>e.entity_id?.startsWith("automation.")));
    return {sensors:sensor?.attributes?.entities||[],automations:auto?.attributes?.entities||[]};
  }
  esc(v){return String(v??"—").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}
  async deleteSensor(id){
    if(!confirm("Retirer l’entrée du registre pour "+id+" ?\nCela ne supprime ni l’appareil ni l’intégration ; elle peut recréer l’entité."))return;
    try{await this._hass.callWS({type:"ha_cleaner/remove_entity",entity_id:id});await this._hass.callWS({type:"ha_cleaner/refresh"});this.render();}
    catch(e){alert("Suppression impossible : "+(e.message||e));}
  }
  async deleteAutomation(row){
    if(!row.automation_id){alert("Aucun identifiant de configuration disponible : suppression non proposée.");return;}
    if(!confirm("Demander à Home Assistant de supprimer "+row.entity_id+" de sa configuration ?"))return;
    try{await this._hass.callApi("DELETE","/api/config/automation/config/"+encodeURIComponent(row.automation_id));await this._hass.callWS({type:"ha_cleaner/refresh"});this.render();}
    catch(e){alert("Home Assistant a refusé la suppression. Cette automatisation n’est peut-être pas gérée par l’éditeur UI.\n"+(e.message||e));}
  }
  async bulk(tab){
    const rows=this.getData()[tab],days=Number(this.shadowRoot.querySelector("#days").value);
    if(!Number.isFinite(days)||days<1){alert("Indique un seuil en jours supérieur ou égal à 1.");return;}
    const candidates=rows.filter(r=>r.inactive_days!=null&&r.inactive_days>=days&&r.status!=="disabled"&&(tab!=="automations"||!!r.automation_id));
    if(!candidates.length){alert("Aucun élément éligible pour ce seuil.");return;}
    const preview=candidates.map(r=>r.entity_id+" — "+r.inactive_days+" j").join("\n");
    if(!confirm("APERÇU : "+candidates.length+" suppression(s)\n\n"+preview+"\n\nConfirmer définitivement ?"))return;
    for(const row of candidates){try{if(tab==="sensors")await this._hass.callWS({type:"ha_cleaner/remove_entity",entity_id:row.entity_id});else await this._hass.callApi("DELETE","/api/config/automation/config/"+encodeURIComponent(row.automation_id));}catch(e){console.warn("Cleaner: échec",row.entity_id,e);}}
    await this._hass.callWS({type:"ha_cleaner/refresh"});this.render();
  }
  render(){
    if(!this._hass)return;
    const data=this.getData(),tab=this._tab||"sensors",rows=data[tab],title=tab==="sensors"?"Capteurs":"Automatisations";
    if(!this.shadowRoot)this.attachShadow({mode:"open"});
    const body=rows.map(r=>'<tr><td><b>'+this.esc(r.name)+'</b><small>'+this.esc(r.entity_id)+'</small></td><td>'+this.esc(r.state)+'</td><td>'+this.esc(r.status)+'</td><td>'+(r.inactive_days==null?"Inconnue":this.esc(r.inactive_days)+" j")+'</td><td><button class="danger" data-id="'+this.esc(r.entity_id)+'" title="Supprimer">🗑</button></td></tr>').join("");
    this.shadowRoot.innerHTML='<style>:host{display:block;padding:24px;color:var(--primary-text-color);font-family:Arial}.wrap{max-width:1200px;margin:auto}.tabs,.toolbar{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin:18px 0}button{padding:10px 15px;border:0;border-radius:8px;cursor:pointer;background:var(--secondary-background-color);color:var(--primary-text-color)}button.active,.primary{background:var(--primary-color);color:white}.danger{color:var(--error-color)}input{width:85px;padding:9px;background:var(--card-background-color);color:var(--primary-text-color);border:1px solid var(--divider-color);border-radius:7px}.card{background:var(--card-background-color);border-radius:12px;overflow:auto}table{width:100%;border-collapse:collapse;min-width:650px}th,td{text-align:left;padding:13px;border-bottom:1px solid var(--divider-color)}th,small,.muted{color:var(--secondary-text-color)}small{display:block;margin-top:4px}</style><div class="wrap"><h1>Home Assistant Cleaner</h1><p class="muted">Nettoyage contrôlé. Chaque suppression nécessite une confirmation.</p><div class="tabs"><button id="sensors" class="'+(tab==="sensors"?"active":"")+'">Capteurs ('+data.sensors.length+')</button><button id="automations" class="'+(tab==="automations"?"active":"")+'">Automatisations ('+data.automations.length+')</button></div><div class="toolbar">Inactifs depuis <input id="days" type="number" min="1" value="30"> jours <button class="primary" id="bulk">Valider et prévisualiser</button></div><div class="card"><table><thead><tr><th>'+title+'</th><th>État</th><th>Statut</th><th>Inactivité</th><th>Action</th></tr></thead><tbody>'+(body||'<tr><td colspan="5">Aucune donnée. Vérifie que l’intégration est chargée.</td></tr>')+'</tbody></table></div></div>';
    this.shadowRoot.querySelector("#sensors").onclick=()=>{this._tab="sensors";this.render()};
    this.shadowRoot.querySelector("#automations").onclick=()=>{this._tab="automations";this.render()};
    this.shadowRoot.querySelector("#bulk").onclick=()=>this.bulk(tab);
    this.shadowRoot.querySelectorAll("[data-id]").forEach(b=>b.onclick=()=>{const row=rows.find(x=>x.entity_id===b.dataset.id);tab==="sensors"?this.deleteSensor(row.entity_id):this.deleteAutomation(row);});
  }
}
customElements.define("ha-cleaner-panel",HACleanerPanel);
