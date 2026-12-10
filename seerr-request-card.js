function t(t,e,s,i){var r,n=arguments.length,o=n<3?e:null===i?i=Object.getOwnPropertyDescriptor(e,s):i;if("object"==typeof Reflect&&"function"==typeof Reflect.decorate)o=Reflect.decorate(t,e,s,i);else for(var a=t.length-1;a>=0;a--)(r=t[a])&&(o=(n<3?r(o):n>3?r(e,s,o):r(e,s))||o);return n>3&&o&&Object.defineProperty(e,s,o),o}"function"==typeof SuppressedError&&SuppressedError;
/**
 * @license
 * Copyright 2019 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */
const e=globalThis,s=e.ShadowRoot&&(void 0===e.ShadyCSS||e.ShadyCSS.nativeShadow)&&"adoptedStyleSheets"in Document.prototype&&"replace"in CSSStyleSheet.prototype,i=Symbol(),r=new WeakMap;let n=class{constructor(t,e,s){if(this._$cssResult$=!0,s!==i)throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");this.cssText=t,this.t=e}get styleSheet(){let t=this.o;const e=this.t;if(s&&void 0===t){const s=void 0!==e&&1===e.length;s&&(t=r.get(e)),void 0===t&&((this.o=t=new CSSStyleSheet).replaceSync(this.cssText),s&&r.set(e,t))}return t}toString(){return this.cssText}};const o=(t,...e)=>{const s=1===t.length?t[0]:e.reduce((e,s,i)=>e+(t=>{if(!0===t._$cssResult$)return t.cssText;if("number"==typeof t)return t;throw Error("Value passed to 'css' function must be a 'css' function result: "+t+". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.")})(s)+t[i+1],t[0]);return new n(s,t,i)},a=s?t=>t:t=>t instanceof CSSStyleSheet?(t=>{let e="";for(const s of t.cssRules)e+=s.cssText;return(t=>new n("string"==typeof t?t:t+"",void 0,i))(e)})(t):t,{is:l,defineProperty:c,getOwnPropertyDescriptor:d,getOwnPropertyNames:h,getOwnPropertySymbols:u,getPrototypeOf:p}=Object,_=globalThis,f=_.trustedTypes,g=f?f.emptyScript:"",m=_.reactiveElementPolyfillSupport,y=(t,e)=>t,v={toAttribute(t,e){switch(e){case Boolean:t=t?g:null;break;case Object:case Array:t=null==t?t:JSON.stringify(t)}return t},fromAttribute(t,e){let s=t;switch(e){case Boolean:s=null!==t;break;case Number:s=null===t?null:Number(t);break;case Object:case Array:try{s=JSON.parse(t)}catch(t){s=null}}return s}},b=(t,e)=>!l(t,e),$={attribute:!0,type:String,converter:v,reflect:!1,useDefault:!1,hasChanged:b};
/**
 * @license
 * Copyright 2017 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */Symbol.metadata??=Symbol("metadata"),_.litPropertyMetadata??=new WeakMap;let w=class extends HTMLElement{static addInitializer(t){this._$Ei(),(this.l??=[]).push(t)}static get observedAttributes(){return this.finalize(),this._$Eh&&[...this._$Eh.keys()]}static createProperty(t,e=$){if(e.state&&(e.attribute=!1),this._$Ei(),this.prototype.hasOwnProperty(t)&&((e=Object.create(e)).wrapped=!0),this.elementProperties.set(t,e),!e.noAccessor){const s=Symbol(),i=this.getPropertyDescriptor(t,s,e);void 0!==i&&c(this.prototype,t,i)}}static getPropertyDescriptor(t,e,s){const{get:i,set:r}=d(this.prototype,t)??{get(){return this[e]},set(t){this[e]=t}};return{get:i,set(e){const n=i?.call(this);r?.call(this,e),this.requestUpdate(t,n,s)},configurable:!0,enumerable:!0}}static getPropertyOptions(t){return this.elementProperties.get(t)??$}static _$Ei(){if(this.hasOwnProperty(y("elementProperties")))return;const t=p(this);t.finalize(),void 0!==t.l&&(this.l=[...t.l]),this.elementProperties=new Map(t.elementProperties)}static finalize(){if(this.hasOwnProperty(y("finalized")))return;if(this.finalized=!0,this._$Ei(),this.hasOwnProperty(y("properties"))){const t=this.properties,e=[...h(t),...u(t)];for(const s of e)this.createProperty(s,t[s])}const t=this[Symbol.metadata];if(null!==t){const e=litPropertyMetadata.get(t);if(void 0!==e)for(const[t,s]of e)this.elementProperties.set(t,s)}this._$Eh=new Map;for(const[t,e]of this.elementProperties){const s=this._$Eu(t,e);void 0!==s&&this._$Eh.set(s,t)}this.elementStyles=this.finalizeStyles(this.styles)}static finalizeStyles(t){const e=[];if(Array.isArray(t)){const s=new Set(t.flat(1/0).reverse());for(const t of s)e.unshift(a(t))}else void 0!==t&&e.push(a(t));return e}static _$Eu(t,e){const s=e.attribute;return!1===s?void 0:"string"==typeof s?s:"string"==typeof t?t.toLowerCase():void 0}constructor(){super(),this._$Ep=void 0,this.isUpdatePending=!1,this.hasUpdated=!1,this._$Em=null,this._$Ev()}_$Ev(){this._$ES=new Promise(t=>this.enableUpdating=t),this._$AL=new Map,this._$E_(),this.requestUpdate(),this.constructor.l?.forEach(t=>t(this))}addController(t){(this._$EO??=new Set).add(t),void 0!==this.renderRoot&&this.isConnected&&t.hostConnected?.()}removeController(t){this._$EO?.delete(t)}_$E_(){const t=new Map,e=this.constructor.elementProperties;for(const s of e.keys())this.hasOwnProperty(s)&&(t.set(s,this[s]),delete this[s]);t.size>0&&(this._$Ep=t)}createRenderRoot(){const t=this.shadowRoot??this.attachShadow(this.constructor.shadowRootOptions);return((t,i)=>{if(s)t.adoptedStyleSheets=i.map(t=>t instanceof CSSStyleSheet?t:t.styleSheet);else for(const s of i){const i=document.createElement("style"),r=e.litNonce;void 0!==r&&i.setAttribute("nonce",r),i.textContent=s.cssText,t.appendChild(i)}})(t,this.constructor.elementStyles),t}connectedCallback(){this.renderRoot??=this.createRenderRoot(),this.enableUpdating(!0),this._$EO?.forEach(t=>t.hostConnected?.())}enableUpdating(t){}disconnectedCallback(){this._$EO?.forEach(t=>t.hostDisconnected?.())}attributeChangedCallback(t,e,s){this._$AK(t,s)}_$ET(t,e){const s=this.constructor.elementProperties.get(t),i=this.constructor._$Eu(t,s);if(void 0!==i&&!0===s.reflect){const r=(void 0!==s.converter?.toAttribute?s.converter:v).toAttribute(e,s.type);this._$Em=t,null==r?this.removeAttribute(i):this.setAttribute(i,r),this._$Em=null}}_$AK(t,e){const s=this.constructor,i=s._$Eh.get(t);if(void 0!==i&&this._$Em!==i){const t=s.getPropertyOptions(i),r="function"==typeof t.converter?{fromAttribute:t.converter}:void 0!==t.converter?.fromAttribute?t.converter:v;this._$Em=i;const n=r.fromAttribute(e,t.type);this[i]=n??this._$Ej?.get(i)??n,this._$Em=null}}requestUpdate(t,e,s,i=!1,r){if(void 0!==t){const n=this.constructor;if(!1===i&&(r=this[t]),s??=n.getPropertyOptions(t),!((s.hasChanged??b)(r,e)||s.useDefault&&s.reflect&&r===this._$Ej?.get(t)&&!this.hasAttribute(n._$Eu(t,s))))return;this.C(t,e,s)}!1===this.isUpdatePending&&(this._$ES=this._$EP())}C(t,e,{useDefault:s,reflect:i,wrapped:r},n){s&&!(this._$Ej??=new Map).has(t)&&(this._$Ej.set(t,n??e??this[t]),!0!==r||void 0!==n)||(this._$AL.has(t)||(this.hasUpdated||s||(e=void 0),this._$AL.set(t,e)),!0===i&&this._$Em!==t&&(this._$Eq??=new Set).add(t))}async _$EP(){this.isUpdatePending=!0;try{await this._$ES}catch(t){Promise.reject(t)}const t=this.scheduleUpdate();return null!=t&&await t,!this.isUpdatePending}scheduleUpdate(){return this.performUpdate()}performUpdate(){if(!this.isUpdatePending)return;if(!this.hasUpdated){if(this.renderRoot??=this.createRenderRoot(),this._$Ep){for(const[t,e]of this._$Ep)this[t]=e;this._$Ep=void 0}const t=this.constructor.elementProperties;if(t.size>0)for(const[e,s]of t){const{wrapped:t}=s,i=this[e];!0!==t||this._$AL.has(e)||void 0===i||this.C(e,void 0,s,i)}}let t=!1;const e=this._$AL;try{t=this.shouldUpdate(e),t?(this.willUpdate(e),this._$EO?.forEach(t=>t.hostUpdate?.()),this.update(e)):this._$EM()}catch(e){throw t=!1,this._$EM(),e}t&&this._$AE(e)}willUpdate(t){}_$AE(t){this._$EO?.forEach(t=>t.hostUpdated?.()),this.hasUpdated||(this.hasUpdated=!0,this.firstUpdated(t)),this.updated(t)}_$EM(){this._$AL=new Map,this.isUpdatePending=!1}get updateComplete(){return this.getUpdateComplete()}getUpdateComplete(){return this._$ES}shouldUpdate(t){return!0}update(t){this._$Eq&&=this._$Eq.forEach(t=>this._$ET(t,this[t])),this._$EM()}updated(t){}firstUpdated(t){}};w.elementStyles=[],w.shadowRootOptions={mode:"open"},w[y("elementProperties")]=new Map,w[y("finalized")]=new Map,m?.({ReactiveElement:w}),(_.reactiveElementVersions??=[]).push("2.1.2");
/**
 * @license
 * Copyright 2017 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */
const A=globalThis,S=t=>t,x=A.trustedTypes,E=x?x.createPolicy("lit-html",{createHTML:t=>t}):void 0,k="$lit$",C=`lit$${Math.random().toFixed(9).slice(2)}$`,q="?"+C,P=`<${q}>`,T=document,U=()=>T.createComment(""),R=t=>null===t||"object"!=typeof t&&"function"!=typeof t,I=Array.isArray,N="[ \t\n\f\r]",O=/<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g,M=/-->/g,L=/>/g,H=RegExp(`>|${N}(?:([^\\s"'>=/]+)(${N}*=${N}*(?:[^ \t\n\f\r"'\`<>=]|("|')|))|$)`,"g"),z=/'/g,j=/"/g,B=/^(?:script|style|textarea|title)$/i,D=(t=>(e,...s)=>({_$litType$:t,strings:e,values:s}))(1),V=Symbol.for("lit-noChange"),W=Symbol.for("lit-nothing"),F=new WeakMap,K=T.createTreeWalker(T,129);function Y(t,e){if(!I(t)||!t.hasOwnProperty("raw"))throw Error("invalid template strings array");return void 0!==E?E.createHTML(e):e}const J=(t,e)=>{const s=t.length-1,i=[];let r,n=2===e?"<svg>":3===e?"<math>":"",o=O;for(let e=0;e<s;e++){const s=t[e];let a,l,c=-1,d=0;for(;d<s.length&&(o.lastIndex=d,l=o.exec(s),null!==l);)d=o.lastIndex,o===O?"!--"===l[1]?o=M:void 0!==l[1]?o=L:void 0!==l[2]?(B.test(l[2])&&(r=RegExp("</"+l[2],"g")),o=H):void 0!==l[3]&&(o=H):o===H?">"===l[0]?(o=r??O,c=-1):void 0===l[1]?c=-2:(c=o.lastIndex-l[2].length,a=l[1],o=void 0===l[3]?H:'"'===l[3]?j:z):o===j||o===z?o=H:o===M||o===L?o=O:(o=H,r=void 0);const h=o===H&&t[e+1].startsWith("/>")?" ":"";n+=o===O?s+P:c>=0?(i.push(a),s.slice(0,c)+k+s.slice(c)+C+h):s+C+(-2===c?e:h)}return[Y(t,n+(t[s]||"<?>")+(2===e?"</svg>":3===e?"</math>":"")),i]};class Z{constructor({strings:t,_$litType$:e},s){let i;this.parts=[];let r=0,n=0;const o=t.length-1,a=this.parts,[l,c]=J(t,e);if(this.el=Z.createElement(l,s),K.currentNode=this.el.content,2===e||3===e){const t=this.el.content.firstChild;t.replaceWith(...t.childNodes)}for(;null!==(i=K.nextNode())&&a.length<o;){if(1===i.nodeType){if(i.hasAttributes())for(const t of i.getAttributeNames())if(t.endsWith(k)){const e=c[n++],s=i.getAttribute(t).split(C),o=/([.?@])?(.*)/.exec(e);a.push({type:1,index:r,name:o[2],strings:s,ctor:"."===o[1]?et:"?"===o[1]?st:"@"===o[1]?it:tt}),i.removeAttribute(t)}else t.startsWith(C)&&(a.push({type:6,index:r}),i.removeAttribute(t));if(B.test(i.tagName)){const t=i.textContent.split(C),e=t.length-1;if(e>0){i.textContent=x?x.emptyScript:"";for(let s=0;s<e;s++)i.append(t[s],U()),K.nextNode(),a.push({type:2,index:++r});i.append(t[e],U())}}}else if(8===i.nodeType)if(i.data===q)a.push({type:2,index:r});else{let t=-1;for(;-1!==(t=i.data.indexOf(C,t+1));)a.push({type:7,index:r}),t+=C.length-1}r++}}static createElement(t,e){const s=T.createElement("template");return s.innerHTML=t,s}}function G(t,e,s=t,i){if(e===V)return e;let r=void 0!==i?s._$Co?.[i]:s._$Cl;const n=R(e)?void 0:e._$litDirective$;return r?.constructor!==n&&(r?._$AO?.(!1),void 0===n?r=void 0:(r=new n(t),r._$AT(t,s,i)),void 0!==i?(s._$Co??=[])[i]=r:s._$Cl=r),void 0!==r&&(e=G(t,r._$AS(t,e.values),r,i)),e}class Q{constructor(t,e){this._$AV=[],this._$AN=void 0,this._$AD=t,this._$AM=e}get parentNode(){return this._$AM.parentNode}get _$AU(){return this._$AM._$AU}u(t){const{el:{content:e},parts:s}=this._$AD,i=(t?.creationScope??T).importNode(e,!0);K.currentNode=i;let r=K.nextNode(),n=0,o=0,a=s[0];for(;void 0!==a;){if(n===a.index){let e;2===a.type?e=new X(r,r.nextSibling,this,t):1===a.type?e=new a.ctor(r,a.name,a.strings,this,t):6===a.type&&(e=new rt(r,this,t)),this._$AV.push(e),a=s[++o]}n!==a?.index&&(r=K.nextNode(),n++)}return K.currentNode=T,i}p(t){let e=0;for(const s of this._$AV)void 0!==s&&(void 0!==s.strings?(s._$AI(t,s,e),e+=s.strings.length-2):s._$AI(t[e])),e++}}class X{get _$AU(){return this._$AM?._$AU??this._$Cv}constructor(t,e,s,i){this.type=2,this._$AH=W,this._$AN=void 0,this._$AA=t,this._$AB=e,this._$AM=s,this.options=i,this._$Cv=i?.isConnected??!0}get parentNode(){let t=this._$AA.parentNode;const e=this._$AM;return void 0!==e&&11===t?.nodeType&&(t=e.parentNode),t}get startNode(){return this._$AA}get endNode(){return this._$AB}_$AI(t,e=this){t=G(this,t,e),R(t)?t===W||null==t||""===t?(this._$AH!==W&&this._$AR(),this._$AH=W):t!==this._$AH&&t!==V&&this._(t):void 0!==t._$litType$?this.$(t):void 0!==t.nodeType?this.T(t):(t=>I(t)||"function"==typeof t?.[Symbol.iterator])(t)?this.k(t):this._(t)}O(t){return this._$AA.parentNode.insertBefore(t,this._$AB)}T(t){this._$AH!==t&&(this._$AR(),this._$AH=this.O(t))}_(t){this._$AH!==W&&R(this._$AH)?this._$AA.nextSibling.data=t:this.T(T.createTextNode(t)),this._$AH=t}$(t){const{values:e,_$litType$:s}=t,i="number"==typeof s?this._$AC(t):(void 0===s.el&&(s.el=Z.createElement(Y(s.h,s.h[0]),this.options)),s);if(this._$AH?._$AD===i)this._$AH.p(e);else{const t=new Q(i,this),s=t.u(this.options);t.p(e),this.T(s),this._$AH=t}}_$AC(t){let e=F.get(t.strings);return void 0===e&&F.set(t.strings,e=new Z(t)),e}k(t){I(this._$AH)||(this._$AH=[],this._$AR());const e=this._$AH;let s,i=0;for(const r of t)i===e.length?e.push(s=new X(this.O(U()),this.O(U()),this,this.options)):s=e[i],s._$AI(r),i++;i<e.length&&(this._$AR(s&&s._$AB.nextSibling,i),e.length=i)}_$AR(t=this._$AA.nextSibling,e){for(this._$AP?.(!1,!0,e);t!==this._$AB;){const e=S(t).nextSibling;S(t).remove(),t=e}}setConnected(t){void 0===this._$AM&&(this._$Cv=t,this._$AP?.(t))}}class tt{get tagName(){return this.element.tagName}get _$AU(){return this._$AM._$AU}constructor(t,e,s,i,r){this.type=1,this._$AH=W,this._$AN=void 0,this.element=t,this.name=e,this._$AM=i,this.options=r,s.length>2||""!==s[0]||""!==s[1]?(this._$AH=Array(s.length-1).fill(new String),this.strings=s):this._$AH=W}_$AI(t,e=this,s,i){const r=this.strings;let n=!1;if(void 0===r)t=G(this,t,e,0),n=!R(t)||t!==this._$AH&&t!==V,n&&(this._$AH=t);else{const i=t;let o,a;for(t=r[0],o=0;o<r.length-1;o++)a=G(this,i[s+o],e,o),a===V&&(a=this._$AH[o]),n||=!R(a)||a!==this._$AH[o],a===W?t=W:t!==W&&(t+=(a??"")+r[o+1]),this._$AH[o]=a}n&&!i&&this.j(t)}j(t){t===W?this.element.removeAttribute(this.name):this.element.setAttribute(this.name,t??"")}}class et extends tt{constructor(){super(...arguments),this.type=3}j(t){this.element[this.name]=t===W?void 0:t}}class st extends tt{constructor(){super(...arguments),this.type=4}j(t){this.element.toggleAttribute(this.name,!!t&&t!==W)}}class it extends tt{constructor(t,e,s,i,r){super(t,e,s,i,r),this.type=5}_$AI(t,e=this){if((t=G(this,t,e,0)??W)===V)return;const s=this._$AH,i=t===W&&s!==W||t.capture!==s.capture||t.once!==s.once||t.passive!==s.passive,r=t!==W&&(s===W||i);i&&this.element.removeEventListener(this.name,this,s),r&&this.element.addEventListener(this.name,this,t),this._$AH=t}handleEvent(t){"function"==typeof this._$AH?this._$AH.call(this.options?.host??this.element,t):this._$AH.handleEvent(t)}}class rt{constructor(t,e,s){this.element=t,this.type=6,this._$AN=void 0,this._$AM=e,this.options=s}get _$AU(){return this._$AM._$AU}_$AI(t){G(this,t)}}const nt=A.litHtmlPolyfillSupport;nt?.(Z,X),(A.litHtmlVersions??=[]).push("3.3.3");const ot=globalThis;
/**
 * @license
 * Copyright 2017 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */class at extends w{constructor(){super(...arguments),this.renderOptions={host:this},this._$Do=void 0}createRenderRoot(){const t=super.createRenderRoot();return this.renderOptions.renderBefore??=t.firstChild,t}update(t){const e=this.render();this.hasUpdated||(this.renderOptions.isConnected=this.isConnected),super.update(t),this._$Do=((t,e,s)=>{const i=s?.renderBefore??e;let r=i._$litPart$;if(void 0===r){const t=s?.renderBefore??null;i._$litPart$=r=new X(e.insertBefore(U(),t),t,void 0,s??{})}return r._$AI(t),r})(e,this.renderRoot,this.renderOptions)}connectedCallback(){super.connectedCallback(),this._$Do?.setConnected(!0)}disconnectedCallback(){super.disconnectedCallback(),this._$Do?.setConnected(!1)}render(){return V}}at._$litElement$=!0,at.finalized=!0,ot.litElementHydrateSupport?.({LitElement:at});const lt=ot.litElementPolyfillSupport;lt?.({LitElement:at}),(ot.litElementVersions??=[]).push("4.2.2");
/**
 * @license
 * Copyright 2017 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */
const ct=t=>(e,s)=>{void 0!==s?s.addInitializer(()=>{customElements.define(t,e)}):customElements.define(t,e)},dt={attribute:!0,type:String,converter:v,reflect:!1,hasChanged:b},ht=(t=dt,e,s)=>{const{kind:i,metadata:r}=s;let n=globalThis.litPropertyMetadata.get(r);if(void 0===n&&globalThis.litPropertyMetadata.set(r,n=new Map),"setter"===i&&((t=Object.create(t)).wrapped=!0),n.set(s.name,t),"accessor"===i){const{name:i}=s;return{set(s){const r=e.get.call(this);e.set.call(this,s),this.requestUpdate(i,r,t,!0,s)},init(e){return void 0!==e&&this.C(i,void 0,t,e),e}}}if("setter"===i){const{name:i}=s;return function(s){const r=this[i];e.call(this,s),this.requestUpdate(i,r,t,!0,s)}}throw Error("Unsupported decorator location: "+i)};
/**
 * @license
 * Copyright 2017 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */function ut(t){return(e,s)=>"object"==typeof s?ht(t,e,s):((t,e,s)=>{const i=e.hasOwnProperty(s);return e.constructor.createProperty(s,t),i?Object.getOwnPropertyDescriptor(e,s):void 0})(t,e,s)}
/**
 * @license
 * Copyright 2017 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */function pt(t){return ut({...t,state:!0,attribute:!1})}const _t=2,ft=3,gt=5,mt=6;function yt(t){if(t instanceof Error&&t.message)return t.message;if("object"==typeof t&&null!==t&&"message"in t){const e=t.message;if("string"==typeof e&&e.trim())return e}return"Seerr request failed"}function vt(t){return t.title||t.name||t.original_title||t.original_name||"Untitled"}function bt(t){return t?t.startsWith("http://")||t.startsWith("https://")?t:`https://image.tmdb.org/t/p/w185${t}`:null}function $t(t){switch(t.media_info?.status){case gt:return"Available";case _t:return"Pending";case ft:return"Processing";case mt:return"Blocked";default:return null}}function wt(t){const e=t?.media_info?.tmdb_id;return"number"==typeof e?e:"number"==typeof t?.id?t.id:null}function At(t){const e=Number(t.status),s=Number(t.media?.media_info?.status);return 3===e?"declined":5===e||s===gt?"available":s===ft?"processing":2===e?"approved":"pending"}function St(t){const e=t.media;if(!e)return null;const s=function(t){const e=t?.media_info?.media_type??t?.media_type;return"tv"===e||"movie"===e?e:t?.name&&!t.title||Array.isArray(t?.seasons)?"tv":"movie"}(e);return"movie"!==s&&"tv"!==s?null:{title:vt(e),mediaType:s,posterUrl:bt(e.poster_path),status:At(t),seasonCount:"number"==typeof t.season_count?t.season_count:null,seasons:null,tmdbId:wt(e),createdAt:t.created_at??null}}function xt(t){if("number"==typeof t&&Number.isInteger(t))return t;if(!t||"object"!=typeof t)return null;const e=t,s=Number(e.season_number??e.seasonNumber);return Number.isInteger(s)?s:null}function Et(t){if(!t||"object"!=typeof t)return[];const e=t;if(Array.isArray(e.seasons)){const t=e.seasons.map(xt).filter(t=>null!==t&&t>0&&t<=80);if(t.length>0)return[...new Set(t)].sort((t,e)=>t-e).map(t=>({season_number:t}))}const s=Number(e.number_of_seasons??e.numberOfSeasons);return Number.isInteger(s)?function(t){return!Number.isInteger(t)||t<1||t>80?[]:Array.from({length:t},(t,e)=>({season_number:e+1}))}(s):[]}async function kt(t,e,s){const i=await t.connection.sendMessagePromise({type:"call_service",domain:"overseerr",service:e,service_data:s,return_response:!0});if(!i?.response)throw new Error("Seerr returned no response");return i.response}let Ct=class extends at{constructor(){super(...arguments),this._entries=[],this._error=null,this._entriesRequested=!1}setConfig(t){this._config={...t,type:"custom:seerr-request-card",config_entry_id:t.config_entry_id??""}}updated(t){t.has("hass")&&this.hass&&!this._entriesRequested&&(this._entriesRequested=!0,this._loadEntries())}async _loadEntries(){try{this._entries=await this.hass.connection.sendMessagePromise({type:"config_entries/get",domain:"overseerr"}),this._error=null}catch(t){this._error=t instanceof Error?t.message:"Could not load Seerr instances"}}_update(t){const e={...this._config,...t};this._config=e,this.dispatchEvent(new CustomEvent("config-changed",{detail:{config:e},bubbles:!0,composed:!0}))}render(){return this._config?D`
      <div class="editor">
        <label>
          Name
          <input
            .value=${this._config.name??""}
            placeholder="Optional card title"
            @input=${t=>{const e=t.target.value;this._update({name:e.trim()?e:void 0})}}
          />
        </label>
        <label>
          Seerr instance
          <select
            .value=${this._config.config_entry_id}
            @change=${t=>this._update({config_entry_id:t.target.value})}
          >
            <option value="">Select a Seerr instance</option>
            ${this._entries.map(t=>D`<option value=${t.entry_id}>${t.title||t.entry_id}</option>`)}
          </select>
        </label>
        <label>
          TMDB API key
          <input
            type="password"
            autocomplete="off"
            .value=${this._config.tmdb_api_key??""}
            placeholder="Needed to list TV seasons"
            @input=${t=>{const e=t.target.value.trim();this._update({tmdb_api_key:e||void 0})}}
          />
        </label>
        ${this._error?D`<p class="error">${this._error}</p>`:""}
      </div>
    `:D``}static{this.styles=o`
    .editor {
      display: flex;
      flex-direction: column;
      gap: 12px;
      padding: 8px 0;
    }

    label {
      display: flex;
      flex-direction: column;
      gap: 4px;
      font-size: 14px;
      color: var(--primary-text-color);
    }

    input,
    select {
      padding: 8px 10px;
      border-radius: 8px;
      border: 1px solid var(--divider-color, #ccc);
      background: var(--card-background-color, #fff);
      color: var(--primary-text-color, #111);
      font: inherit;
    }

    .error {
      margin: 0;
      color: var(--error-color, #b00020);
      font-size: 13px;
    }
  `}};t([ut({attribute:!1})],Ct.prototype,"hass",void 0),t([pt()],Ct.prototype,"_config",void 0),t([pt()],Ct.prototype,"_entries",void 0),t([pt()],Ct.prototype,"_error",void 0),Ct=t([ct("seerr-request-card-editor")],Ct);window.customCards=window.customCards||[],window.customCards.push({type:"seerr-request-card",name:"Seerr Request Card",description:"Search Seerr and request movies or specific TV seasons.",preview:!0});let qt=class extends at{constructor(){super(...arguments),this._query="",this._results=[],this._loading=!1,this._error=null,this._latestError=null,this._requestingId=null,this._requestedIds=new Set,this._requests=[],this._lastRequest=null,this._picker=null,this._knownSeasons=[],this._selectedSeasons=new Set,this._allSeasons=!0,this._seasonText="",this._pickerError=null,this._seasonsLoading=!1,this._searchToken=0,this._loadedEntry=null,this._eventEntityId=null,this._eventBaseline=null,this._seasonLookup=0,this._lookedUpSeasons=new Map}static async getConfigElement(){return document.createElement("seerr-request-card-editor")}static async getStubConfig(t){try{const e=await t.connection.sendMessagePromise({type:"config_entries/get",domain:"overseerr"});return{type:"custom:seerr-request-card",config_entry_id:1===e.length?e[0].entry_id:""}}catch{return{type:"custom:seerr-request-card",config_entry_id:""}}}getCardSize(){return 4+this._results.length}setConfig(t){if(!t)throw new Error("Seerr Request Card configuration is missing");this.config={...t,type:"custom:seerr-request-card",config_entry_id:t.config_entry_id??""}}disconnectedCallback(){super.disconnectedCallback(),this._searchTimer&&clearTimeout(this._searchTimer)}updated(t){const e=this.config?.config_entry_id;if(this.hass&&e&&(t.has("hass")||t.has("config"))&&this._loadedEntry!==e&&(this._loadedEntry=e,this._eventBaseline=null,this._eventEntityId=null,this._loadLatest(),this._resolveEventEntity()),t.has("hass")&&this._applyEventUpdate(),t.has("_picker")&&this._picker){const t=this.renderRoot.querySelector('[data-testid="action-reveal"]'),e=()=>t?.scrollIntoView({block:"nearest",inline:"nearest"});t&&!window.matchMedia("(prefers-reduced-motion: reduce)").matches?t.addEventListener("animationend",()=>e(),{once:!0}):e()}}render(){if(!this.config)return D``;if(!this.config.config_entry_id)return D`<ha-card><div class="card">Select a Seerr instance in the card editor.</div></ha-card>`;const t=this._query.trim().length>0;return D`
      <ha-card>
        <div class="card">
          ${this.config.name?D`<h2 class="title">${this.config.name}</h2>`:""}
          <input
            class="search"
            data-testid="search"
            type="search"
            placeholder="Search Seerr"
            @input=${this._onSearchInput}
          />
          ${this._loading?D`<p class="hint" data-testid="loading">Searching…</p>`:""}
          ${this._error?D`<p class="error" data-testid="error">${this._error}</p>`:""}
          ${!t||this._loading||this._error||0!==this._results.length?"":D`<p class="hint" data-testid="no-results">No results for “${this._query}”.</p>`}
          <div class="results">${this._results.map(t=>this._renderResult(t))}</div>
          ${this._renderLastRequest()}
        </div>
      </ha-card>
    `}_renderResult(t){const e=$t(t),s=this._requestedIds.has(t.id),i=function(t){const e="movie"===t.media_type?t.release_date:t.first_air_date;return e&&String(e).slice(0,4)||null}(t),r=["movie"===t.media_type?"Movie":"TV show",i].filter(Boolean).join(" · "),n=s?"Requested":e,o=bt(t.poster_path),a=this._picker?.id===t.id&&this._picker.media_type===t.media_type;return D`
      <div class="result ${a?"open":""}" data-testid="result" data-id=${t.id}>
        <button
          type="button"
          class="badge"
          aria-expanded=${a?"true":"false"}
          @click=${()=>{this._openResult(t)}}
        >
          <div class="poster">${o?D`<img src=${o} alt="" />`:D`<span>${"movie"===t.media_type?"Film":"TV"}</span>`}</div>
          <div class="info">
            <div class="result-title">${vt(t)}</div>
            <div class="meta">${r}</div>
          </div>
          ${n?D`<span class="status status-${n.toLowerCase()}" data-testid="result-badge">${n}</span>`:""}
        </button>
        ${a?D`<div class="reveal" data-testid="action-reveal"><div class="reveal-clip">${this._renderPicker()}</div></div>`:""}
      </div>
    `}_renderPicker(){const t=this._picker;if(!t)return D``;const e=this._knownSeasons.length>0,s="tv"!==t.media_type;return D`
      <section class="picker" data-testid=${s?"movie-actions":"season-picker"}>
        ${s?"":D`
              <div class="eyebrow">Seasons</div>
              ${this._seasonsLoading?D`<p class="hint" data-testid="seasons-loading">Looking up seasons…</p>`:e?this._renderSeasonButtons():this._renderUnknownSeasons()}
            `}
        ${this._pickerError?D`<p class="error">${this._pickerError}</p>`:""}
        ${this._renderActionButtons(t)}
      </section>
    `}_renderActionButtons(t){const e=null!==$t(t)||this._requestedIds.has(t.id),s=this._requestingId===t.id;return D`
      <div class="picker-actions">
        <button type="button" class="ghost" data-testid="cancel-seasons" @click=${this._closePicker}>Cancel</button>
        <button
          type="button"
          data-testid="confirm-seasons"
          ?disabled=${s||e||this._seasonsLoading}
          @click=${()=>{this._confirmSeasons()}}
        >
          ${s?"Requesting…":"Request"}
        </button>
      </div>
    `}_renderSeasonButtons(){const t=this._knownSeasons.map(t=>t.season_number),e=t.every(t=>this._selectedSeasons.has(t));return D`
      <div class="season-grid" data-testid="season-buttons" role="group">
        ${t.map(t=>D`
            <button
              type="button"
              class="seg"
              data-testid="season"
              data-season=${t}
              aria-pressed=${this._selectedSeasons.has(t)?"true":"false"}
              @click=${()=>this._pressSeason(t)}
            >
              ${t}
            </button>
          `)}
        <button type="button" class="seg" data-testid="select-all" aria-pressed=${e?"true":"false"} @click=${this._pressAll}>
          All
        </button>
      </div>
    `}_renderUnknownSeasons(){return D`
      <div class="season-grid" role="group">
        <button
          type="button"
          class="seg"
          data-testid="all-seasons"
          aria-pressed=${this._allSeasons?"true":"false"}
          @click=${this._pressUnknownAll}
        >
          All
        </button>
      </div>
      <label class="manual">
        Season numbers
        <input
          data-testid="season-numbers"
          placeholder="1, 2, 4"
          .value=${this._seasonText}
          @input=${t=>{this._seasonText=t.target.value,this._seasonText.trim()&&(this._allSeasons=!1)}}
        />
      </label>
      <p class="hint">
        ${this.config.tmdb_api_key?.trim()?"Type season numbers, or leave them empty with All selected.":"Add a TMDB API key in the card settings to list the seasons. You can still type them here."}
      </p>
    `}_renderLastRequest(){const t=this._lastRequest;if(!t)return D`<section class="latest empty" data-testid="last-request">${this._latestError??"No requests yet."}</section>`;const e=function(t){return"tv"!==t.mediaType?null:t.seasons&&t.seasons.length>0?`Seasons ${t.seasons.join(", ")}`:t.seasons&&0===t.seasons.length?"All seasons":"number"==typeof t.seasonCount?1===t.seasonCount?"1 season":`${t.seasonCount} seasons`:null}(t);return D`
      <section class="latest" data-testid="last-request">
        <div class="poster small">
          ${t.posterUrl?D`<img src=${t.posterUrl} alt="" />`:D`<span>${"movie"===t.mediaType?"Film":"TV"}</span>`}
        </div>
        <div class="info">
          <div class="eyebrow">Last request</div>
          <div class="result-title">${t.title}</div>
          <div class="meta">${"movie"===t.mediaType?"Movie":"TV show"}${e?` · ${e}`:""}</div>
          <span class="status status-${t.status}" data-testid="last-status">${function(t){switch(t){case"pending":return"Pending";case"approved":return"Approved";case"processing":return"Processing";case"available":return"Available";case"declined":return"Declined";case"failed":return"Failed";default:return t}}(t.status)}</span>
        </div>
      </section>
    `}_onSearchInput(t){this._query=t.target.value,this._searchTimer&&clearTimeout(this._searchTimer),this._searchTimer=setTimeout(()=>{this._search()},300)}async _search(){const t=this._query.trim(),e=++this._searchToken;if(!t)return this._results=[],this._error=null,this._loading=!1,void this._closePicker();this._loading=!0,this._error=null;try{const s=await async function(t,e,s){return((await kt(t,"search_media",{config_entry_id:e,query:s})).results??[]).filter(t=>"movie"===t.media_type||"tv"===t.media_type)}(this.hass,this.config.config_entry_id,t);if(e!==this._searchToken)return;this._results=s,this._closePickerUnlessListed(s)}catch(t){if(e!==this._searchToken)return;this._results=[],this._error=yt(t),this._closePicker()}finally{e===this._searchToken&&(this._loading=!1)}}async _loadLatest(){const t=this.config.config_entry_id;try{const e=await async function(t,e){return(await kt(t,"get_requests",{config_entry_id:e,sort_order:"added"})).requests??[]}(this.hass,t);if(this.config.config_entry_id!==t)return;this._requests=e,this._latestError=null;const s=function(t){const e=t.map(t=>({request:t,view:St(t)})).filter(t=>null!==t.view);return 0===e.length?null:(e.sort((t,e)=>String(e.view.createdAt??"").localeCompare(String(t.view.createdAt??""))),e[0].view)}(e);if(!s)return;const i=this._lastRequest;if(i?.createdAt&&s.createdAt&&s.createdAt<i.createdAt&&i.tmdbId!==s.tmdbId)return;const r=i?.tmdbId===s.tmdbId?i.seasons:null;this._lastRequest={...s,seasons:r}}catch(t){this._latestError=yt(t)}}async _resolveEventEntity(){const t=this.config.config_entry_id;try{const e=await this.hass.connection.sendMessagePromise({type:"config/entity_registry/list"});if(this.config.config_entry_id!==t)return;const s=e.find(e=>"overseerr"===e.platform&&e.unique_id===`${t}-media`);this._eventEntityId=s?.entity_id??null,this._eventBaseline=null,this._applyEventUpdate()}catch{this._eventEntityId=null}}_applyEventUpdate(){if(!this._eventEntityId||!this.hass)return;const t=this.hass.states[this._eventEntityId];if(!t)return;const e=`${t.last_changed??""}|${t.state}`;if(null===this._eventBaseline)return void(this._eventBaseline=e);if(e===this._eventBaseline)return;this._eventBaseline=e;const s=function(t){if(!t)return null;const e=function(t){switch(t){case"pending":return"pending";case"approved":case"auto_approved":return"approved";case"available":return"available";case"failed":return"failed";case"declined":return"declined";default:return null}}(t.state),s=t.attributes.media;if(!e||"object"!=typeof s||null===s)return null;const i=s,r=Number(i.tmdb_id),n=t.attributes.entity_picture,o=t.attributes.subject;return{title:"string"==typeof o&&o.trim()?o:"Request",mediaType:"tv"===i.media_type?"tv":"movie",posterUrl:"string"==typeof n&&n?n:null,status:e,seasonCount:null,seasons:null,tmdbId:Number.isFinite(r)?r:null,createdAt:t.last_changed??null}}(t);s&&(this._lastRequest&&null!==this._lastRequest.tmdbId&&this._lastRequest.tmdbId===s.tmdbId?this._lastRequest={...this._lastRequest,title:s.title||this._lastRequest.title,posterUrl:s.posterUrl??this._lastRequest.posterUrl,status:s.status}:this._lastRequest=s)}_seasonsFor(t){const e=function(t,e){for(const s of t){const t=s.media;if(!t||wt(t)!==e)continue;const i=Et(t);if(i.length>0)return i}return[]}(this._requests,t.id);if(e.length>0)return e;const s=Et(t);return s.length>0?s:this._lookedUpSeasons.get(t.id)??[]}_applyKnownSeasons(t){this._knownSeasons=t,this._selectedSeasons=new Set(t.map(t=>t.season_number)),this._allSeasons=!0}async _openResult(t){if(this._picker?.id===t.id&&this._picker.media_type===t.media_type)return void this._closePicker();if("tv"!==t.media_type)return this._seasonLookup+=1,this._picker=t,this._pickerError=null,this._seasonsLoading=!1,void(this._knownSeasons=[]);const e=++this._seasonLookup,s=this._seasonsFor(t);if(this._picker=t,this._pickerError=null,this._seasonText="",this._applyKnownSeasons(s),s.length>0)return void(this._seasonsLoading=!1);const i=this.config.tmdb_api_key?.trim()??"";if(i){this._seasonsLoading=!0;try{const s=await async function(t,e){const s=e.trim();if(!s)return[];const i=new URL(`https://api.themoviedb.org/3/tv/${t}`);i.searchParams.set("api_key",s);const r=await fetch(i,{signal:AbortSignal.timeout(8e3)});return r.ok?Et(await r.json()):[]}(t.id,i);if(e!==this._seasonLookup||this._picker?.id!==t.id)return;s.length>0&&this._lookedUpSeasons.set(t.id,s),this._applyKnownSeasons(s)}catch{if(e!==this._seasonLookup)return;this._applyKnownSeasons([])}finally{e===this._seasonLookup&&(this._seasonsLoading=!1)}}else this._seasonsLoading=!1}_pressAll(){this._selectedSeasons=new Set(this._knownSeasons.map(t=>t.season_number))}_pressUnknownAll(){this._allSeasons=!this._allSeasons,this._allSeasons&&(this._seasonText="")}_pressSeason(t){const e=new Set(this._selectedSeasons);e.has(t)?e.delete(t):e.add(t),this._selectedSeasons=e}_closePicker(){this._picker=null,this._pickerError=null}_closePickerUnlessListed(t){const e=this._picker;if(!e)return;t.some(t=>t.id===e.id&&t.media_type===e.media_type)||this._closePicker()}async _confirmSeasons(){const t=this._picker;if(!t)return;if(this._seasonsLoading)return;if("tv"!==t.media_type)return void await this._submit(t);if(this._knownSeasons.length>0){const e=[...this._selectedSeasons].sort((t,e)=>t-e);if(0===e.length)return void(this._pickerError="Select at least one season.");const s=this._knownSeasons.every(t=>this._selectedSeasons.has(t.season_number));return void await this._submit(t,s?void 0:e)}const e=function(t){const e=t.trim();if(!e)return[];const s=e.split(/[^0-9]+/).filter(Boolean);if(0===s.length)return null;const i=s.map(t=>Number(t)).filter(t=>Number.isInteger(t)&&t>0);return i.length!==s.length?null:[...new Set(i)].sort((t,e)=>t-e)}(this._seasonText);null!==e?e.length>0?await this._submit(t,e):this._allSeasons?await this._submit(t):this._pickerError="Select at least one season.":this._pickerError="Enter season numbers separated by commas."}async _submit(t,e){this._requestingId=t.id,this._pickerError=null;try{await async function(t,e,s,i,r){const n={config_entry_id:e,media_type:s,media_id:i};r&&r.length>0&&(n.seasons=r),await kt(t,"request_media",n)}(this.hass,this.config.config_entry_id,t.media_type,t.id,e),this._requestedIds=new Set(this._requestedIds).add(t.id),this._lastRequest={title:vt(t),mediaType:t.media_type,posterUrl:bt(t.poster_path),status:"pending",seasonCount:e&&e.length>0?e.length:null,seasons:"tv"===t.media_type?e??[]:null,tmdbId:t.id,createdAt:(new Date).toISOString()},this._picker=null,this._notify(`Requested ${vt(t)} in Seerr`),await this._loadLatest()}catch(e){const s=yt(e);this._picker?this._pickerError=s:this._error=s,this._notify(`Could not request ${vt(t)}: ${s}`)}finally{this._requestingId=null}}_notify(t){this.dispatchEvent(new CustomEvent("hass-notification",{detail:{message:t},bubbles:!0,composed:!0}))}static{this.styles=o`
    :host {
      display: block;
    }

    ha-card {
      display: block;
      background: var(--card-background-color, #fff);
      color: var(--primary-text-color, #111);
      border-radius: var(--ha-card-border-radius, 12px);
      overflow: hidden;
    }

    .card {
      display: flex;
      flex-direction: column;
      gap: 12px;
      padding: 16px;
    }

    .title {
      margin: 0;
      font-size: 18px;
    }

    .search,
    .manual input {
      width: 100%;
      box-sizing: border-box;
      padding: 10px 12px;
      border-radius: 8px;
      border: 1px solid var(--divider-color, #ccc);
      background: var(--card-background-color, #fff);
      color: inherit;
      font: inherit;
    }

    .hint,
    .error {
      margin: 0;
      font-size: 13px;
    }

    .hint {
      color: var(--secondary-text-color, #666);
    }

    .error {
      color: var(--error-color, #b00020);
    }

    .results {
      display: flex;
      flex-direction: column;
      gap: 8px;
      max-height: min(70vh, 32rem);
      overflow-x: hidden;
      overflow-y: auto;
      -webkit-overflow-scrolling: touch;
      overscroll-behavior-y: contain;
      touch-action: pan-y;
    }

    .result,
    .latest {
      display: flex;
      gap: 12px;
      padding: 8px;
      border-radius: 8px;
      background: var(--secondary-background-color, #f4f4f4);
    }

    .result {
      flex-direction: column;
      align-items: stretch;
    }

    .latest {
      align-items: center;
    }

    button.badge {
      display: flex;
      align-items: center;
      gap: 12px;
      width: 100%;
      min-width: 0;
      margin: 0;
      padding: 0;
      border: none;
      border-radius: 0;
      background: transparent;
      color: inherit;
      font: inherit;
      font-weight: 400;
      text-align: left;
      text-transform: none;
      cursor: pointer;
    }

    button.badge .status {
      margin-top: 0;
    }

    .latest.empty {
      color: var(--secondary-text-color, #666);
      font-size: 14px;
    }

    .poster {
      width: 48px;
      height: 72px;
      flex: 0 0 auto;
      display: flex;
      align-items: center;
      justify-content: center;
      overflow: hidden;
      border-radius: 4px;
      background: var(--divider-color, #ddd);
      font-size: 11px;
    }

    .poster.small {
      width: 40px;
      height: 60px;
    }

    .poster img {
      width: 100%;
      height: 100%;
      object-fit: cover;
    }

    .info {
      flex: 1;
      min-width: 0;
    }

    .result-title,
    .eyebrow {
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }

    .result-title {
      font-weight: 600;
    }

    .eyebrow {
      font-size: 11px;
      letter-spacing: 0.04em;
      text-transform: uppercase;
      color: var(--secondary-text-color, #666);
    }

    .meta {
      font-size: 12px;
      color: var(--secondary-text-color, #666);
    }

    button {
      flex: 0 0 auto;
      border: none;
      border-radius: 16px;
      padding: 6px 12px;
      background: var(--primary-color, #03a9f4);
      color: var(--text-primary-color, #fff);
      font-size: 12px;
      font-weight: 600;
      text-transform: uppercase;
      cursor: pointer;
    }

    button:disabled {
      opacity: 0.6;
      cursor: default;
    }

    button.ghost {
      background: transparent;
      color: var(--primary-text-color, #111);
      border: 1px solid var(--divider-color, #ccc);
    }

    .reveal {
      display: grid;
      grid-template-rows: 0fr;
      animation: season-slide 420ms cubic-bezier(0.22, 1, 0.36, 1) forwards;
    }

    .reveal-clip {
      min-height: 0;
      overflow: hidden;
    }

    .picker {
      display: flex;
      flex-direction: column;
      gap: 8px;
      margin-top: 8px;
      padding-top: 8px;
      border-top: 1px solid var(--divider-color, #ccc);
      opacity: 0;
      transform: translateY(-12px);
      animation: season-rise 420ms cubic-bezier(0.22, 1, 0.36, 1) forwards;
    }

    @keyframes season-slide {
      to {
        grid-template-rows: 1fr;
      }
    }

    @keyframes season-rise {
      to {
        opacity: 1;
        transform: translateY(0);
      }
    }

    @media (prefers-reduced-motion: reduce) {
      .reveal,
      .picker {
        animation: none;
        grid-template-rows: 1fr;
        opacity: 1;
        transform: none;
      }
    }

    .manual {
      display: flex;
      flex-direction: column;
      align-items: stretch;
      gap: 8px;
      font-size: 14px;
    }

    .season-grid {
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 6px 0;
    }

    button.seg {
      width: 100%;
      min-width: 0;
      margin: 0;
      border-radius: 0;
      border: 1px solid var(--divider-color, #888);
      border-left-width: 0;
      padding: 8px 0;
      background: transparent;
      color: var(--primary-text-color, #111);
      font-size: 13px;
      font-weight: 600;
    }

    .season-grid button.seg:nth-child(4n + 1) {
      border-left-width: 1px;
      border-radius: 16px 0 0 16px;
    }

    .season-grid button.seg:nth-child(4n) {
      border-radius: 0 16px 16px 0;
    }

    .season-grid button.seg:last-child {
      border-top-right-radius: 16px;
      border-bottom-right-radius: 16px;
    }

    .season-grid button.seg:nth-child(4n + 1):last-child {
      border-radius: 16px;
    }

    button.seg[aria-pressed='true'] {
      z-index: 1;
      background: var(--primary-color, #03a9f4);
      border-color: var(--primary-color, #03a9f4);
      color: var(--text-primary-color, #fff);
    }

    button.seg[aria-pressed='true']:has(+ button.seg[aria-pressed='true']:not(:nth-child(4n + 1))) {
      border-right-color: transparent;
    }

    button.seg[aria-pressed='true'] + button.seg[aria-pressed='true']:not(:nth-child(4n + 1)) {
      box-shadow: inset 2px 0 0 #fff;
    }

    .picker-actions {
      display: flex;
      justify-content: flex-end;
      gap: 8px;
    }

    .status {
      display: inline-block;
      margin-top: 4px;
      padding: 2px 8px;
      border-radius: 12px;
      font-size: 11px;
      font-weight: 600;
      background: var(--divider-color, #ddd);
    }

    .status-available {
      background: var(--success-color, #2e7d32);
      color: #fff;
    }

    .status-pending,
    .status-approved,
    .status-processing {
      background: var(--warning-color, #f9a825);
      color: var(--text-primary-color, #111);
    }

    .status-declined,
    .status-failed {
      background: var(--error-color, #b00020);
      color: #fff;
    }
  `}};t([ut({attribute:!1,hasChanged:()=>!0})],qt.prototype,"hass",void 0),t([pt()],qt.prototype,"config",void 0),t([pt()],qt.prototype,"_query",void 0),t([pt()],qt.prototype,"_results",void 0),t([pt()],qt.prototype,"_loading",void 0),t([pt()],qt.prototype,"_error",void 0),t([pt()],qt.prototype,"_latestError",void 0),t([pt()],qt.prototype,"_requestingId",void 0),t([pt()],qt.prototype,"_requestedIds",void 0),t([pt()],qt.prototype,"_requests",void 0),t([pt()],qt.prototype,"_lastRequest",void 0),t([pt()],qt.prototype,"_picker",void 0),t([pt()],qt.prototype,"_knownSeasons",void 0),t([pt()],qt.prototype,"_selectedSeasons",void 0),t([pt()],qt.prototype,"_allSeasons",void 0),t([pt()],qt.prototype,"_seasonText",void 0),t([pt()],qt.prototype,"_pickerError",void 0),t([pt()],qt.prototype,"_seasonsLoading",void 0),qt=t([ct("seerr-request-card")],qt);export{qt as SeerrRequestCard};
