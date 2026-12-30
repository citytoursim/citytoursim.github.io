// Changed something here? Raise the number behind films.js? in the pages, or recent visitors keep the old copy for a while.
// All public films: data/videos.json has every film found so far, our counter knows the newest within minutes.
function allFilms(){
  function get(u,o){return fetch(u,o).then(function(r){if(!r.ok)throw r.status;return r.json()}).then(function(d){return d.videos||[]}).catch(function(){return []})}
  var stop=new AbortController(); setTimeout(function(){stop.abort()},4000);     // never let the page wait for it
  return Promise.all([get('/data/videos.json',{cache:'no-cache'}),get('https://votes.citytoursim.workers.dev/films',{signal:stop.signal})]).then(function(r){
    var rows={}; r[0].concat(r[1]).forEach(function(v){if(/^[\w-]{11}$/.test(v.id))rows[v.id]=v});
    return Object.keys(rows).map(function(k){return rows[k]}).sort(function(a,b){return a.published<b.published?1:a.published>b.published?-1:0});
  });
}

// Everything that changes over time follows from the films themselves: a city counts as filmed once it has three.
var CITIES={sf:['San Francisco','United States'],ghent:['Ghent','Belgium'],amsterdam:['Amsterdam','Netherlands'],barcelona:['Barcelona','Spain'],
  capetown:['Cape Town','South Africa'],chicago:['Chicago','United States'],hongkong:['Hong Kong','Hong Kong'],kyoto:['Kyoto','Japan'],lisbon:['Lisbon','Portugal'],
  london:['London','United Kingdom'],mexicocity:['Mexico City','Mexico'],nyc:['New York','United States'],paris:['Paris','France'],prague:['Prague','Czechia'],
  rio:['Rio de Janeiro','Brazil'],rome:['Rome','Italy'],singapore:['Singapore','Singapore'],sydney:['Sydney','Australia'],tokyo:['Tokyo','Japan'],venice:['Venice','Italy']};
function filmed(films){
  var n={}; films.forEach(function(v){if(CITIES[v.city])n[v.city]=(n[v.city]||0)+1});
  Object.keys(n).forEach(function(c){if(n[c]<3)delete n[c]}); return n;
}
// what a city's card says and where it goes: [text, link]
function cityCard(id,n){
  if(id==='sf')return ['Take the tour','/san-francisco/'];
  if(n[id])return [n[id]+' films','/?city='+id+'#watch'];
  return id==='ghent'?['Belgium','']:['Vote for it','/vote/?for='+id];
}
// the row of cities on the title screens: the ones with films first
function cityStrip(ul,n,here){
  var ids=Object.keys(CITIES), first=ids.filter(function(c){return c==='sf'||n[c]}), more=ul.lastElementChild;
  first.concat(ids.filter(function(c){return first.indexOf(c)<0})).slice(0,6).forEach(function(c){
    var to=c===here?['You are here','']:cityCard(c,n), li=document.createElement('li'), a=document.createElement(to[1]?'a':'div'), im=new Image(), s=document.createElement('span'), l=document.createElement('small');
    a.className='card'+(c==='sf'?' on':''); if(to[1])a.href=to[1]; im.src='/img/city-'+c+'.webp'; im.alt=''; s.textContent=CITIES[c][0]; l.textContent=to[0];
    s.appendChild(l); a.append(im,s); li.appendChild(a); more.before(li);
  });
  while(ul.children.length>7)ul.firstElementChild.remove();
}
