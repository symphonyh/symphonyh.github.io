source "https://rubygems.org"

gem "jekyll"
gem 'jekyll-feed'
gem 'jekyll-sitemap'
gem 'jekyll-theme-tao'
gem "webrick", "~> 1.7"

# Ruby 3.4 起，部分标准库由「默认 gem」降为「随附 gem」，bundler 只放行
# Gemfile 里声明过的 gem，不声明就报 LoadError。全站 gem 里一共三处，缺一不可：
#   csv        ← jekyll-4.3.3/lib/jekyll.rb
#   base64     ← em-websocket-0.5.3/lib/em-websocket/handshake04.rb（serve 的 livereload）
#   bigdecimal ← liquid-4.0.4/lib/liquid/standardfilters.rb
gem "csv"
gem "base64"
gem "bigdecimal", "~> 3.1"
