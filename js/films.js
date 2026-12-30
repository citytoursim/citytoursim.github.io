// All public films: data/videos.json has every film found so far, our counter knows the newest within minutes.
function allFilms(){
  function get(u,o){return fetch(u,o).then(function(r){if(!r.ok)throw r.status;return r.json()}).then(function(d){return d.videos||[]}).catch(function(){return []})}
  var stop=new AbortController(); setTimeout(function(){stop.abort()},4000);     // never let the page wait for it
  return Promise.all([get('/data/videos.json',{cache:'no-cache'}),get('https://votes.citytoursim.workers.dev/films',{signal:stop.signal})]).then(function(r){
    var rows={}; r[0].concat(r[1]).forEach(function(v){if(/^[\w-]{11}$/.test(v.id))rows[v.id]=v});
    return Object.keys(rows).map(function(k){return rows[k]}).sort(function(a,b){return a.published<b.published?1:a.published>b.published?-1:0});
  });
}
